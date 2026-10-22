"""Phase 4 Step 5: the scorer and feasibility nodes, the origin check and the
"nothing fits the budget" path, on the real reference CSVs with no network."""

import os
from datetime import date

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from planner import pricing, reference
from planner.graph.build import AFTER_FEASIBILITY_MAP, build_graph
from planner.graph.nodes.chat import build_prompt
from planner.graph.nodes.constraints import check_origin
from planner.graph.nodes.feasibility import SHORTLIST_SIZE, make_feasibility
from planner.graph.nodes.orchestrator import after_feasibility
from planner.graph.nodes.scorer import CANDIDATES, make_scorer
from planner.models import Preferences, TripInputs
from tests.fakes import FakeChat

PREFS = Preferences(settings=["hills"], moods=["calm"], interests=["trekking"], pace="slow")
TRIP = TripInputs(origin_city="Delhi", start_date=date(2026, 11, 20), nights=4,
                  adults=2, children=0, budget_inr=80000, modes=["train", "bus"])

scorer = make_scorer(reference.destinations)
feasibility = make_feasibility(reference.destinations, reference.origins)


def state(trip=TRIP, prefs=PREFS, **extra):
    return {"messages": [], "phase": "selection", "preferences": prefs.model_dump(mode="json"),
            "trip": trip.model_dump(mode="json"), **extra}


def scored(trip=TRIP, prefs=PREFS):
    s = state(trip, prefs)
    return {**s, **scorer(s)}


# --- scorer ----------------------------------------------------------------------

def test_scorer_keeps_the_top_candidates_best_first():
    candidates = scorer(state())["candidates"]
    assert len(candidates) >= CANDIDATES
    scores = [c["score"] for c in candidates]
    assert scores == sorted(scores, reverse=True)
    # Beyond the 10th, only places tied with it are kept.
    assert all(s == scores[CANDIDATES - 1] for s in scores[CANDIDATES:])
    by_id = {d.id: d for d in reference.destinations()}
    assert "hills" in by_id[candidates[0]["dest_id"]].settings
    assert candidates[0]["floor_inr"] == 0   # priced by feasibility, next


def test_scorer_uses_the_start_month():
    # Same preferences, different season: the order changes.
    winter = [c["dest_id"] for c in scorer(state())["candidates"]]
    summer = [c["dest_id"] for c in
              scorer(state(TRIP.model_copy(update={"start_date": date(2027, 5, 20)})))["candidates"]]
    assert winter != summer


# --- feasibility ------------------------------------------------------------------

def test_feasibility_keeps_affordable_candidates_best_score_then_cheapest():
    s = scored()
    kept = feasibility(s)["candidates"]
    assert 0 < len(kept) <= SHORTLIST_SIZE
    keys = [(-c["score"], c["floor_inr"]) for c in kept]
    assert keys == sorted(keys)
    origin = reference.find_origin("Delhi")
    for c in kept:
        dest = next(d for d in reference.destinations() if d.id == c["dest_id"])
        assert c["floor_inr"] == pricing.cost_floor(TRIP, origin, dest) <= TRIP.budget_inr
        assert c["typical_inr"] > c["floor_inr"]


def test_ties_go_to_the_cheaper_floor_not_the_alphabet():
    # Delhi, hills: seven places tie at the top score; alphabetically Coorg
    # and Gangtok came first, now Kasol and Nainital (the cheapest) do.
    s = scored()
    top = max(c["score"] for c in s["candidates"])
    tied = [c for c in s["candidates"] if c["score"] == top]
    assert len(tied) > SHORTLIST_SIZE   # the case this rule exists for
    origin, by_id = reference.find_origin("Delhi"), {d.id: d for d in reference.destinations()}
    priced = [(pricing.cost_floor(TRIP, origin, by_id[c["dest_id"]]), c["dest_id"]) for c in tied]
    floors = sorted((f, i) for f, i in priced if f is not None and f <= TRIP.budget_inr)
    kept = feasibility(s)["candidates"]
    assert [c["dest_id"] for c in kept] == [i for _, i in floors][:SHORTLIST_SIZE]
    assert [c["dest_id"] for c in kept][:2] == ["kasol", "nainital"]


def test_a_better_score_beats_a_cheaper_floor():
    cands = [{"dest_id": "jaipur", "name": "Jaipur", "score": 0.5},
             {"dest_id": "havelock", "name": "Havelock", "score": 0.9}]
    rich = TRIP.model_copy(update={"budget_inr": 500000, "modes": ["flight", "train", "bus"]})
    kept = feasibility({**state(rich), "candidates": cands})["candidates"]
    assert [c["dest_id"] for c in kept] == ["havelock", "jaipur"]


def test_feasibility_drops_candidates_over_budget():
    s = scored()
    floors = sorted(feasibility(s)["candidates"], key=lambda c: c["floor_inr"])
    tight = TRIP.model_copy(update={"budget_inr": floors[0]["floor_inr"]})   # only the cheapest fits
    kept = feasibility({**s, "trip": tight.model_dump(mode="json")})["candidates"]
    assert [c["dest_id"] for c in kept] == [floors[0]["dest_id"]]


def test_nothing_fits_goes_back_to_constraints_with_the_cheapest_floor():
    poor = TRIP.model_copy(update={"budget_inr": 1000})
    update = feasibility(scored(poor))
    assert update["candidates"] == [] and update["phase"] == "constraints"
    shortfall = update["shortfall"]
    assert shortfall["budget_inr"] == 1000 and shortfall["cheapest_floor_inr"] > 1000
    # The cheapest really is the cheapest of the scored candidates.
    origin = reference.find_origin("Delhi")
    by_name = {d.name: d for d in reference.destinations()}
    floors = [pricing.cost_floor(poor, origin, by_name[c["name"]]) for c in scored(poor)["candidates"]]
    assert shortfall["cheapest_floor_inr"] == min(f for f in floors if f is not None)
    assert after_feasibility(update) == "chat"


def test_unreachable_candidates_give_a_shortfall_without_a_price():
    # Island only, bus only: Havelock can't be reached at any price.
    island = Preferences(settings=["beach"])
    s = {**state(TRIP.model_copy(update={"modes": ["bus"]}), island),
         "candidates": [{"dest_id": "havelock", "name": "Havelock", "score": 1.0}]}
    shortfall = feasibility(s)["shortfall"]
    assert shortfall["cheapest_name"] is None and shortfall["cheapest_floor_inr"] is None


def test_feasibility_asks_again_for_an_unknown_origin():
    s = scored()
    s["trip"] = {**s["trip"], "origin_city": "Atlantis"}
    update = feasibility(s)
    assert update["phase"] == "constraints" and update["trip"]["origin_city"] is None
    assert "Atlantis" in update["trip_problems"][0]


def test_after_feasibility_shows_the_shortlist_when_something_fits():
    assert after_feasibility({"candidates": [{"dest_id": "x"}]}) == "shortlist"
    assert after_feasibility({"candidates": []}) == "chat"


# --- the origin check (constraints node) --------------------------------------------

def test_known_alias_is_stored_as_the_city():
    found, problems = check_origin(TripInputs(origin_city="bangalore"), reference.origins())
    assert found.origin_city == "Bengaluru" and problems == []


def test_unknown_city_is_dropped_with_the_list_of_cities():
    found, problems = check_origin(TripInputs(origin_city="Mysore", nights=3), reference.origins())
    assert found.origin_city is None and found.nights == 3
    assert "Mysore" in problems[0] and "Bengaluru" in problems[0]


# --- chat --------------------------------------------------------------------------

def test_chat_names_the_cheapest_floor_and_suggests_changes():
    shortfall = {"budget_inr": 10000, "cheapest_name": "Rishikesh", "cheapest_floor_inr": 15200}
    prompt = build_prompt(state(phase="constraints", shortfall=shortfall), date(2026, 10, 22))
    assert "Rs 10,000" in prompt and "Rishikesh" in prompt and "Rs 15,200" in prompt
    assert "bigger budget" in prompt


def test_chat_suggests_another_mode_when_nothing_is_reachable():
    shortfall = {"budget_inr": 10000, "cheapest_name": None, "cheapest_floor_inr": None}
    trip = TRIP.model_copy(update={"modes": ["bus"]})
    prompt = build_prompt(state(trip, phase="constraints", shortfall=shortfall), date(2026, 10, 22))
    assert "reached by bus" in prompt and "another way to travel" in prompt


# --- the whole graph -------------------------------------------------------------------

def config():
    return {"configurable": {"thread_id": "trip-1"}}


def run(graph, text):
    updates = graph.stream(Command(resume=text), config(), stream_mode="updates")
    return [name for u in updates for name in u if name != "__interrupt__"]


def test_route_map_points_at_existing_nodes():
    graph = build_graph(FakeChat(responses=["x"]), InMemorySaver())
    assert set(AFTER_FEASIBILITY_MAP.values()) <= set(graph.nodes)


def test_complete_trip_is_scored_and_priced_then_too_small_a_budget_is_fixed():
    poor = TRIP.model_copy(update={"budget_inr": 1000})
    model = FakeChat(responses=["ok"], extractions=[PREFS, poor, TripInputs(budget_inr=80000)])
    graph = build_graph(model, InMemorySaver(), today=lambda: date(2026, 10, 22))
    graph.invoke({"messages": []}, config())
    run(graph, "calm hills, trekking, slow")

    # Budget too small: priced, nothing fits, back to constraints with the reason.
    assert run(graph, "from Delhi, 1000 rupees") == ["wait_for_user", "constraints", "scorer", "feasibility", "chat"]
    values = graph.get_state(config()).values
    assert values["phase"] == "constraints" and values["candidates"] == []
    assert values["shortfall"]["cheapest_floor_inr"] > 1000

    # A bigger budget: constraints clears the shortfall, and the trip is priced again.
    run(graph, "ok, make it 80k")
    values = graph.get_state(config()).values
    assert values["phase"] == "selection" and values["shortfall"] is None
    assert 0 < len(values["candidates"]) <= SHORTLIST_SIZE
    assert all(c["floor_inr"] <= 80000 for c in values["candidates"])


# --- Neon (RUN_INTEGRATION=1) ------------------------------------------------------------

@pytest.mark.skipif(os.environ.get("RUN_INTEGRATION") != "1", reason="set RUN_INTEGRATION=1 to run")
def test_neon_tables_hold_the_same_rows_as_the_csvs():
    import tomllib
    from pathlib import Path

    import psycopg

    from planner.db import read_destinations, read_origins

    secrets = tomllib.loads((Path(__file__).parent.parent / ".streamlit" / "secrets.toml")
                            .read_text(encoding="utf-8"))
    with psycopg.connect(secrets["DATABASE_URL"], prepare_threshold=None) as conn:
        assert sorted(read_destinations(conn), key=lambda d: d.id) == \
            sorted(reference.destinations(), key=lambda d: d.id)
        assert sorted(read_origins(conn), key=lambda o: o.city) == \
            sorted(reference.origins(), key=lambda o: o.city)
