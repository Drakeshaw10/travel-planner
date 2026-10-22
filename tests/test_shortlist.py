"""Phase 4 Step 6: the shortlist node's reasons, picking a place, the chat
prompts around them, and the shortlist cards in the app. No network."""

from datetime import date

import pytest
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import planner.graph.nodes.chat as chat
from planner import reference
from planner.graph.build import build_graph
from planner.graph.nodes.shortlist import MAX_REASON_CHARS, fallback_reason, make_shortlist, trim
from planner.models import Preferences, Reason, ShortlistReasons, TripInputs
from tests.fakes import FakeChat, StructuredFake
from ui.shortlist import format_inr

PREFS = Preferences(settings=["hills"], moods=["calm"], interests=["trekking"], pace="slow")
CANDIDATES = [
    {"dest_id": "kasol", "name": "Kasol", "score": 0.95, "floor_inr": 14560, "typical_inr": 23327, "reason": ""},
    {"dest_id": "nainital", "name": "Nainital", "score": 0.95, "floor_inr": 19011, "typical_inr": 30687, "reason": ""},
]


def run_node(results, candidates=CANDIDATES):
    fake = StructuredFake(results)
    node = make_shortlist(fake, reference.destinations)
    update = node({"messages": [], "preferences": PREFS.model_dump(mode="json"), "candidates": candidates})
    return fake, update


def reasons(update):
    return {c["dest_id"]: c["reason"] for c in update["candidates"]}


# --- the shortlist node -------------------------------------------------------------

def test_one_call_writes_every_reason():
    fake, update = run_node([ShortlistReasons(reasons=[
        Reason(dest_id="kasol", reason="Quiet Parvati valley trails."),
        Reason(dest_id="nainital", reason="Calm lake walks in the hills.")])])
    assert len(fake.calls) == 1 and fake.options["method"] == "json_schema"
    assert reasons(update) == {"kasol": "Quiet Parvati valley trails.", "nainital": "Calm lake walks in the hills."}
    # Order, scores and prices are untouched: the model only writes words.
    assert [(c["dest_id"], c["floor_inr"]) for c in update["candidates"]] == [("kasol", 14560), ("nainital", 19011)]


def test_prompt_lists_the_places_and_forbids_prices():
    fake, _ = run_node([ShortlistReasons()])
    system = fake.calls[0][0]
    assert isinstance(system, SystemMessage)
    assert '"id": "kasol"' in system.content and '"trekking"' in system.content
    assert "Never mention prices" in system.content


def test_missing_unknown_or_blank_reasons_fall_back_to_the_tags():
    _, update = run_node([ShortlistReasons(reasons=[
        Reason(dest_id="goa", reason="Not on the list."),
        Reason(dest_id="nainital", reason="   ")])])
    kasol = next(d for d in reference.destinations() if d.id == "kasol")
    assert reasons(update)["kasol"] == fallback_reason(PREFS, kasol)
    assert "hills" in reasons(update)["nainital"]
    assert "goa" not in reasons(update)


def test_two_bad_answers_still_give_a_shortlist():
    fake, update = run_node(["bad json", "bad again"])
    assert len(fake.calls) == 2   # retried once, as for the other structured nodes
    assert all(r.startswith("A good match for") for r in reasons(update).values())


def test_long_reasons_are_trimmed_at_a_word():
    text = trim("word " * 100)
    assert len(text) <= MAX_REASON_CHARS + 1 and text.endswith("…") and "  " not in text


def test_a_new_shortlist_clears_an_earlier_pick():
    _, update = run_node([ShortlistReasons()])
    assert update["selected"] is None


# --- picking -------------------------------------------------------------------------

def pick(monkeypatch, state, dest_id):
    monkeypatch.setattr(chat, "interrupt", lambda value: {"action": chat.PICK, "dest_id": dest_id})
    return chat.wait_for_user(state)


def test_pick_records_the_choice_and_moves_to_planning(monkeypatch):
    update = pick(monkeypatch, {"phase": "selection", "user_turns": 7, "candidates": CANDIDATES}, "nainital")
    assert update["selected"] == "nainital" and update["phase"] == "planning"
    assert update["messages"][0].content == "Let's go with Nainital."
    assert update["user_turns"] == 8


@pytest.mark.parametrize("state", [
    {"phase": "selection", "candidates": CANDIDATES},   # not on the shortlist
    {"phase": "planning", "candidates": CANDIDATES},    # the shortlist isn't showing
])
def test_pick_rejects_a_place_off_the_current_shortlist(monkeypatch, state):
    dest_id = "goa" if state["phase"] == "selection" else "kasol"
    with pytest.raises(ValueError, match="current shortlist"):
        pick(monkeypatch, state, dest_id)


# --- chat prompts ----------------------------------------------------------------------

def test_chat_introduces_the_shortlist_without_prices():
    shortlisted = [{**c, "reason": f"Why {c['name']}"} for c in CANDIDATES]
    text = chat.build_prompt({"messages": [], "phase": "selection", "candidates": shortlisted}, date(2026, 10, 22))
    assert "- Kasol: Why Kasol" in text and "- Nainital: Why Nainital" in text
    assert "don't suggest any other place" in text and "don't state prices" in text


def test_chat_after_a_pick_names_the_place():
    shortlisted = [{**c, "reason": "lake walks"} for c in CANDIDATES]
    state = {"messages": [], "phase": "planning", "candidates": shortlisted, "selected": "nainital"}
    text = chat.build_prompt(state, date(2026, 10, 22))
    assert "chosen Nainital" in text and "Don't invent an itinerary" in text


# --- the whole graph ----------------------------------------------------------------------

TRIP = TripInputs(origin_city="Delhi", start_date=date(2026, 11, 20), nights=4,
                  adults=2, children=0, budget_inr=40000, modes=["train", "bus"])


def config():
    return {"configurable": {"thread_id": "trip-1"}}


def run(graph, resume):
    updates = graph.stream(Command(resume=resume), config(), stream_mode="updates")
    return [name for u in updates for name in u if name != "__interrupt__"]


def test_shortlist_then_pick_then_change_details_refreshes_it():
    reasons_ = ShortlistReasons(reasons=[Reason(dest_id="kasol", reason="Trails by the river.")])
    model = FakeChat(responses=["ok"], extractions=[PREFS, TRIP, reasons_, TripInputs(), TripInputs(nights=3)])
    graph = build_graph(model, InMemorySaver(), today=lambda: date(2026, 10, 22))
    graph.invoke({"messages": []}, config())
    run(graph, "calm hills, trekking, slow")

    assert run(graph, "Delhi, 20 Nov, 4 nights, 2 of us, 40k, train or bus") == \
        ["wait_for_user", "constraints", "scorer", "feasibility", "shortlist", "chat"]
    values = graph.get_state(config()).values
    assert values["candidates"][0] == {**values["candidates"][0], "dest_id": "kasol", "reason": "Trails by the river."}
    assert all(c["reason"] for c in values["candidates"])   # the rest got fallbacks

    assert run(graph, {"action": chat.PICK, "dest_id": "nainital"}) == ["wait_for_user", "chat"]
    values = graph.get_state(config()).values
    assert values["phase"] == "planning" and values["selected"] == "nainital"

    # Change the trip: a fresh shortlist, and the old pick is cleared.
    run(graph, chat.CHANGE_DETAILS)
    assert run(graph, "make it 3 nights")[-2:] == ["shortlist", "chat"]
    values = graph.get_state(config()).values
    assert values["phase"] == "selection" and values["selected"] is None
    assert values["trip"]["nights"] == 3


# --- ui -------------------------------------------------------------------------------------

@pytest.mark.parametrize("amount, text", [(950, "₹950"), (14560, "₹14,560"), (123456, "₹1,23,456"),
                                          (12345678, "₹1,23,45,678")])
def test_rupees_use_indian_grouping(amount, text):
    assert format_inr(amount) == text
