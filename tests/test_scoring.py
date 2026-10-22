"""planner/scoring.py: each term of the formula, then rank() on made-up and real rows."""

import random

import pytest

from planner import reference, scoring
from planner.models import Destination, Preferences


def place(id="somewhere", **fields) -> Destination:
    """A valid Destination with plain defaults; tests override only what they check."""
    row = {"id": id, "name": id.title(), "state": "Kerala", "lat": 10.0, "lon": 76.0,
           "settings": ["beach"], "moods": ["calm"], "interests": ["food"], "tags_avoid": [],
           "best_months": [11, 12, 1, 2], "crowd_level": 3, "airport_iata": "COK",
           "station_code": None, "road_access": True, "airport_road_km": 30, "hotel_budget_inr": 1500,
           "hotel_mid_inr": 4000, "hotel_upscale_inr": 10000, "daily_spend_inr": 1200,
           "updated_on": "2026-10-21"}
    return Destination.model_validate({**row, **fields})


def test_match_is_the_share_of_wanted_tags_and_neutral_when_none():
    assert scoring.match(["beach", "hills"], ["beach", "city"]) == 0.5
    assert scoring.match(["beach"], ["beach", "city"]) == 1.0
    assert scoring.match(["desert"], ["beach"]) == 0.0
    assert scoring.match([], ["beach"]) == scoring.NEUTRAL


@pytest.mark.parametrize("month, expected", [(12, 1.0), (10, 0.5), (3, 0.5), (6, 0.0)])
def test_season_fit_full_in_a_best_month_half_next_to_one(month, expected):
    assert scoring.season_fit(month, [11, 12, 1, 2]) == expected


def test_season_fit_wraps_from_december_to_january():
    assert scoring.season_fit(12, [1]) == 0.5
    assert scoring.season_fit(1, [12]) == 0.5


def test_crowd_fit_only_counts_when_crowds_are_avoided():
    assert scoring.crowd_fit(["crowds"], 1) == 1.0
    assert scoring.crowd_fit(["crowds"], 5) == 0.0
    assert scoring.crowd_fit(["crowds"], 3) == 0.5
    assert scoring.crowd_fit([], 5) == scoring.NEUTRAL


def test_heat_and_rain_do_not_count_in_a_best_month_but_cold_does():
    d = place(tags_avoid=["heat", "rain", "cold"], best_months=[12])
    avoid = ["heat", "rain", "cold"]
    assert scoring.avoid_hits(avoid, d, month=12) == 1   # only cold
    assert scoring.avoid_hits(avoid, d, month=6) == 3


def test_score_adds_the_weighted_terms():
    prefs = Preferences(settings=["beach", "hills"], moods=["calm"], interests=["food", "trekking"],
                        avoid=["crowds", "long drives"])
    d = place(crowd_level=5, tags_avoid=["crowds"])
    # S 0.5, M 1, I 0.5, T 1 (December), C 0 (busiest), A 1 (crowds)
    expected = 0.35 * 0.5 + 0.25 * 1 + 0.20 * 0.5 + 0.10 * 1 + 0.10 * 0 - 0.20 * 1
    assert scoring.score_destination(prefs, 12, d) == pytest.approx(expected)


def test_empty_preferences_score_every_place_on_season_alone():
    prefs = Preferences()
    in_season, off_season = place("a", best_months=[12]), place("b", best_months=[6])
    assert scoring.score_destination(prefs, 12, in_season) - scoring.score_destination(prefs, 12, off_season) \
        == pytest.approx(scoring.W_SEASON)


def test_rank_orders_best_first_and_keeps_k():
    prefs = Preferences(settings=["hills"], moods=["calm"], interests=["trekking"])
    rows = [place("beachy"), place("hilly", settings=["hills"], interests=["trekking"]),
            place("half", settings=["hills"])]
    ranked = scoring.rank(prefs, 12, rows, k=2)
    assert [c.dest_id for c in ranked] == ["hilly", "half"]
    assert ranked[0].name == "Hilly" and ranked[0].score > ranked[1].score
    assert ranked[0].floor_inr == 0 and ranked[0].reason == ""   # filled by later nodes


def test_rank_breaks_ties_by_id_whatever_the_input_order():
    rows = [place(f"p{i}") for i in range(6)]
    random.Random(1).shuffle(rows)
    assert [c.dest_id for c in scoring.rank(Preferences(), 12, rows, k=6)] == [f"p{i}" for i in range(6)]


def test_rank_on_the_real_table_fits_obvious_requests():
    rows = list(reference.destinations())
    hills = scoring.rank(Preferences(settings=["hills"], moods=["calm"], interests=["trekking"]), 5, rows, k=5)
    # Only three places have a beach and nightlife; after them come cities that
    # match the mood and interest but not the setting, which is right.
    beach = scoring.rank(Preferences(settings=["beach"], moods=["social"], interests=["nightlife"]), 12, rows, k=3)
    by_id = {d.id: d for d in rows}
    assert all("hills" in by_id[c.dest_id].settings for c in hills)
    assert {c.dest_id for c in beach} == {"north-goa", "south-goa", "puducherry"}
