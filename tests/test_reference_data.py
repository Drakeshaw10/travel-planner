"""Checks every row of planner/data/*.csv, so a typo in hand-edited data fails
here instead of producing a wrong price in the app."""

import pytest

from planner import reference
from planner.models import Destination


@pytest.fixture(scope="module")
def dests():
    return reference.destinations()


def test_all_destination_rows_are_valid(dests):
    assert len(dests) >= 30


def test_destination_ids_are_unique(dests):
    ids = [d.id for d in dests]
    assert len(ids) == len(set(ids))


def test_every_setting_has_somewhere_to_go(dests):
    """Each setting the profiler can store must match at least one destination,
    otherwise a user who wants it can never get a good match."""
    from planner.models import SETTINGS
    offered = {s for d in dests for s in d.settings}
    assert set(SETTINGS) <= offered


def test_every_interest_and_mood_is_offered(dests):
    from planner.models import INTERESTS, MOODS
    assert set(MOODS) <= {m for d in dests for m in d.moods}
    assert set(INTERESTS) <= {i for d in dests for i in d.interests}


def test_places_without_road_access_have_no_station(dests):
    for d in dests:
        if not d.road_access:
            assert d.station_code is None, d.id


def test_origins_are_valid_and_unique():
    names = [o.city.lower() for o in reference.origins()]
    aliases = [a for o in reference.origins() for a in o.aliases]
    assert len(names) >= 15
    assert len(set(names + aliases)) == len(names) + len(aliases), "a name or alias is used twice"


@pytest.mark.parametrize(("typed", "city"), [
    ("Pune", "Pune"), ("  pune ", "Pune"), ("Bangalore", "Bengaluru"),
    ("bombay", "Mumbai"), ("Gurgaon", "Delhi"), ("Cochin", "Kochi"),
])
def test_find_origin_matches_names_and_aliases(typed, city):
    assert reference.find_origin(typed).city == city


@pytest.mark.parametrize("typed", ["Atlantis", "", None, "Pun"])
def test_find_origin_unknown_returns_none(typed):
    assert reference.find_origin(typed) is None


def test_fare_tables():
    train, bus, bands = reference.train_fares(), reference.bus_fares(), reference.flight_bands()
    assert {"sleeper", "3a", "2a"} <= set(train)
    assert train["sleeper"].inr_per_km < train["3a"].inr_per_km < train["2a"].inr_per_km
    assert {"ordinary", "ac_sleeper"} <= set(bus)
    assert [b.max_km for b in bands] == sorted(b.max_km for b in bands)
    assert all(a.one_way_inr <= b.one_way_inr for a, b in zip(bands, bands[1:]))
    assert bands[-1].max_km > 4000  # covers the longest trip in India


# --- the strict row model rejects typos ---------------------------------------

GOOD = {"id": "test-place", "name": "Test", "state": "Goa", "lat": "15.5", "lon": "73.8",
        "settings": "beach", "moods": "calm", "interests": "food", "tags_avoid": "",
        "best_months": "11|12", "crowd_level": "3", "airport_iata": "GOI", "station_code": "", "airport_road_km": "30", "station_road_km": "",
        "road_access": "true", "hotel_budget_inr": "1000", "hotel_mid_inr": "2000",
        "hotel_upscale_inr": "5000", "daily_spend_inr": "800", "updated_on": "2026-10-09"}


def test_good_row_parses_lists_and_blanks():
    d = Destination.model_validate(GOOD)
    assert d.best_months == [11, 12] and d.tags_avoid == [] and d.station_code is None


@pytest.mark.parametrize("change", [
    {"settings": "seaside"},          # not in the vocabulary
    {"settings": ""},                 # needs at least one
    {"best_months": "13"},
    {"best_months": "1|1"},
    {"crowd_level": "6"},
    {"lat": "73.8", "lon": "15.5"},   # swapped
    {"airport_iata": "goi"},
    {"hotel_mid_inr": "500"},         # bands out of order
    {"id": "Test Place"},
])
def test_bad_rows_are_rejected(change):
    with pytest.raises(ValueError):
        Destination.model_validate({**GOOD, **change})
