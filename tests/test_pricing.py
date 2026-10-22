"""planner/pricing.py: fares, the cost floor and daily spend, worked out by hand."""

import pytest

from planner import pricing, reference
from planner.models import TripInputs
from tests.test_scoring import place


def origin(city: str):
    return reference.find_origin(city)


def dest(id: str):
    return next(d for d in reference.destinations() if d.id == id)


def trip(**fields) -> TripInputs:
    return TripInputs(**{"nights": 3, "adults": 2, "children": 0, "modes": ["flight", "train", "bus"], **fields})


def test_distance_is_straight_line():
    # Mumbai to Delhi is about 1,150 km as the crow flies.
    mumbai = origin("Mumbai")
    delhi = place(lat=28.61, lon=77.21)
    assert pricing.distance_km(mumbai, delhi) == pytest.approx(1150, rel=0.02)


def test_ground_fares_use_route_distance_and_the_minimum_fare():
    # 1000 km straight = 1300 km by rail; sleeper 0.50/km = 650 one way; x2 ways x2 people.
    assert pricing.round_trip_estimate("train", 1000, 2) == 2600
    # 10 km is below sleeper's 150 minimum fare.
    assert pricing.round_trip_estimate("train", 10, 2) == 2 * 150 * 2
    # Mid band travels 3A: 1.30/km.
    assert pricing.round_trip_estimate("train", 1000, 1, "mid") == round(2 * 1.30 * 1300)
    assert pricing.round_trip_estimate("bus", 100, 1, "mid") == round(2 * max(400, 2.20 * 130))


def test_flight_fares_come_from_the_distance_band():
    assert pricing.round_trip_estimate("flight", 500, 1) == 2 * 3500    # band limits are inclusive
    assert pricing.round_trip_estimate("flight", 501, 1) == 2 * 4500
    assert pricing.round_trip_estimate("flight", 5000, 2) == 2 * 9500 * 2


def test_modes_available():
    assert pricing.modes_available(origin("Chennai"), dest("havelock")) == ["flight"]      # island, no train
    assert "flight" not in pricing.modes_available(origin("Kochi"), dest("alappuzha"))     # same airport
    assert "flight" not in pricing.modes_available(origin("Mumbai"), dest("lonavala"))     # too close
    assert "bus" not in pricing.modes_available(origin("Delhi"), dest("varkala"))          # too far by road
    assert pricing.modes_available(origin("Delhi"), dest("jaipur")) == ["flight", "train", "bus"]


def test_floor_matches_the_lld_formula_by_hand():
    t = trip(nights=3, adults=3, children=1, modes=["train"])
    o, d = origin("Delhi"), dest("jaipur")
    km = pricing.distance_km(o, d)
    transport = round(2 * max(150, 0.50 * km * 1.3) * 4)
    stay = 3 * 2 * d.hotel_budget_inr          # 3 adults need 2 rooms; the child shares
    spend = 4 * 4 * d.daily_spend_inr          # 4 days, 4 people
    assert pricing.cost_floor(t, o, d) == transport + stay + spend


def test_estimate_picks_the_cheapest_allowed_mode():
    e = pricing.estimate(trip(), origin("Delhi"), dest("jaipur"))
    assert e.mode == "train"       # sleeper beats ordinary bus and a flight
    assert pricing.estimate(trip(modes=["flight"]), origin("Delhi"), dest("jaipur")).mode == "flight"


def test_typical_costs_more_than_the_floor():
    o, d = origin("Bengaluru"), dest("coorg")
    floor, typical = pricing.estimate(trip(), o, d), pricing.estimate(trip(), o, d, "mid")
    assert typical.total > floor.total and typical.stay > floor.stay


def test_unreachable_is_none_not_a_price():
    assert pricing.cost_floor(trip(modes=["bus", "train"]), origin("Chennai"), dest("havelock")) is None


def test_pricing_needs_nights_adults_and_modes():
    with pytest.raises(ValueError, match="nights"):
        pricing.cost_floor(TripInputs(adults=2, modes=["train"]), origin("Delhi"), dest("jaipur"))


def test_unknown_children_count_as_none():
    o, d = origin("Delhi"), dest("jaipur")
    assert pricing.cost_floor(trip(children=None), o, d) == pricing.cost_floor(trip(children=0), o, d)


def test_daily_spend_items_cover_every_day_and_add_up():
    t, d = trip(nights=2, adults=2, children=1), dest("jaipur")
    items = pricing.daily_spend_items(t, d)
    assert [i.day for i in items] == [1, 1, 2, 2, 3, 3]
    assert {i.kind for i in items} == {"food", "local"}
    assert all(i.is_estimate and i.source == "estimate" for i in items)
    assert sum(i.amount_inr for i in items) == pricing.estimate(t, origin("Delhi"), d).spend


def test_every_destination_is_reachable_from_every_origin_with_all_modes():
    missing = [(o.city, d.id) for o in reference.origins() for d in reference.destinations()
               if pricing.cost_floor(trip(), o, d) is None]
    assert missing == []


# --- the last leg (station or airport to the destination) -------------------------

def test_last_leg_is_priced_like_a_bus_and_short_hops_are_free():
    d = place(station_code="XYZ", station_road_km=60, airport_road_km=8)
    # 60 km by ordinary bus: max(100, 1.20 x 60) = 100 each way, x2 ways x2 people.
    assert pricing.last_leg_estimate("train", d, 2) == 2 * 100 * 2
    assert pricing.last_leg_estimate("train", d, 1, "mid") == 2 * 400   # AC fare's minimum
    assert pricing.last_leg_estimate("flight", d, 2) == 0                 # 8 km: daily local transport
    assert pricing.last_leg_estimate("bus", d, 2) == 0                    # the bus goes all the way


def test_an_arrival_point_over_the_cap_rules_that_mode_out():
    far = place(lat=12.0, lon=77.0, station_code="XYZ", station_road_km=pricing.LAST_LEG_MAX_KM + 1,
                airport_road_km=pricing.LAST_LEG_MAX_KM + 1)
    assert pricing.modes_available(origin("Delhi"), far) == []
    at_cap = far.model_copy(update={"station_road_km": pricing.LAST_LEG_MAX_KM})
    assert pricing.modes_available(origin("Delhi"), at_cap) == ["train"]


def test_the_cheapest_mode_is_judged_door_to_door():
    # About 100 km from Delhi. The sleeper fare (150 minimum) is a little below
    # the bus (1.20/km x 127 road km), but the station is 190 km from the place
    # and the bus stops in it, so the bus is cheaper door to door.
    d = place(lat=28.61, lon=78.23, station_code="XYZ", station_road_km=190, airport_road_km=5)
    o, km = origin("Delhi"), pricing.distance_km(origin("Delhi"), d)
    assert pricing.round_trip_estimate("train", km, 1) < pricing.round_trip_estimate("bus", km, 1)
    e = pricing.estimate(trip(modes=["train", "bus"], adults=1), o, d)
    assert e.mode == "bus" and e.last_leg == 0
    assert e.total == e.transport + e.last_leg + e.stay + e.spend


def test_the_floor_includes_the_last_leg():
    o, d = origin("Delhi"), dest("nainital")   # Kathgodam station, 44 km by road
    t = trip(modes=["train"])
    e = pricing.estimate(t, o, d)
    assert e.last_leg == pricing.last_leg_estimate("train", d, 2) > 0
    assert pricing.cost_floor(t, o, d) == e.total
