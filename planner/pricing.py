"""Cost estimates from the reference tables (LLD.md "Feasibility and cost floor").

    floor = transport_min + nights x rooms x hotel_budget + (nights + 1) x travellers x daily_spend

No API calls: feasibility prices every candidate with this, so it must be free
and instant. Every number here is an estimate from planner/data/ and is shown
to the user as one. Live SerpApi prices come later and replace the transport
and hotel parts for the chosen destination only.
"""

import math
from dataclasses import dataclass
from typing import Literal

from planner import reference
from planner.geo import ROUTE_FACTOR, straight_km
from planner.models import Destination, Origin, PricedItem, TripInputs

Band = Literal["budget", "mid", "upscale"]

# The hotel band also sets the class of travel: someone in a mid-range hotel
# rarely takes a sleeper-class train. LLD.md changes only the hotel for
# `typical_inr`; matching the travel class makes "typical" a believable trip.
TRAIN_CLASS: dict[str, str] = {"budget": "sleeper", "mid": "3a", "upscale": "2a"}
BUS_TYPE: dict[str, str] = {"budget": "ordinary", "mid": "ac_sleeper", "upscale": "ac_sleeper"}

# Limits on which modes are plausible. Not in LLD.md; without them the floor
# could be a flight to a town 80 km away, or a 3,000 km bus ride.
MIN_FLIGHT_KM = 200   # straight line; closer than this there are no useful flights (Mumbai-Lonavala)
MAX_BUS_KM = 1000     # by road; about 18-20 hours, the longest overnight buses

# The last leg, from the airport or station to the destination, by road
# (airport_road_km / station_road_km, measured by Geoapify at build time).
# Further than LAST_LEG_MAX_KM and that way in isn't practical: the user's
# rule (2026-10-22). No destination is that far today (the most is Hampi,
# 168 km from Hubballi airport), so this guards places added later.
LAST_LEG_MAX_KM = 200
# A short hop is covered by daily_spend_inr, which includes local transport.
LOCAL_KM = 10
# Priced like a bus over the road distance (BUS_TYPE by band), so a budget
# trip takes the local bus and a mid-range one roughly a shared taxi.

# daily_spend_inr is food and local transport together (planner/data/README.md).
# The split is an assumption, used only to show two lines instead of one.
FOOD_SHARE = 0.6


def distance_km(origin: Origin, dest: Destination) -> float:
    """Straight-line distance. Ground fares multiply it by ROUTE_FACTOR (1.3)."""
    return straight_km(origin.lat, origin.lon, dest.lat, dest.lon)


def modes_available(origin: Origin, dest: Destination) -> list[str]:
    """The travel modes that can plausibly reach `dest` from `origin`."""
    km = distance_km(origin, dest)
    modes = []
    # Same airport (Kochi to Alappuzha): flying makes no sense.
    if (km >= MIN_FLIGHT_KM and origin.airport_iata != dest.airport_iata
            and dest.airport_road_km <= LAST_LEG_MAX_KM):
        modes.append("flight")
    # No station_code means no station with useful trains within 60 km (the build's rule).
    if dest.station_code and dest.station_road_km <= LAST_LEG_MAX_KM:
        modes.append("train")
    if dest.road_access and km * ROUTE_FACTOR <= MAX_BUS_KM:
        modes.append("bus")
    return modes


def round_trip_estimate(mode: str, km: float, travellers: int, band: Band = "budget") -> int:
    """Return fare for the whole group. `km` is straight-line distance.

    Children pay full fare here. Indian trains and planes charge young children
    less, but a floor that is slightly high is safer than one that is too low.
    """
    if mode == "flight":
        one_way = next(b.one_way_inr for b in reference.flight_bands() if km <= b.max_km)
    else:
        fare = (reference.train_fares()[TRAIN_CLASS[band]] if mode == "train"
                else reference.bus_fares()[BUS_TYPE[band]])
        one_way = max(fare.min_inr, fare.inr_per_km * km * ROUTE_FACTOR)
    return round(2 * one_way * travellers)


def last_leg_km(mode: str, dest: Destination) -> int:
    """Road km from where `mode` arrives to the destination. A bus goes all the way."""
    if mode == "flight":
        return dest.airport_road_km
    if mode == "train":
        return dest.station_road_km
    return 0


def last_leg_estimate(mode: str, dest: Destination, travellers: int, band: Band = "budget") -> int:
    """Return fare for the group from the airport or station to the destination and back."""
    km = last_leg_km(mode, dest)
    if km <= LOCAL_KM:
        return 0
    fare = reference.bus_fares()[BUS_TYPE[band]]
    return round(2 * max(fare.min_inr, fare.inr_per_km * km) * travellers)


@dataclass(frozen=True)
class Estimate:
    """A whole-trip estimate split into its parts, so a screen can show why it costs this."""

    mode: str         # the cheapest allowed mode, which `transport` is priced on
    transport: int    # the main journey, return
    last_leg: int     # airport or station to the destination, return
    stay: int
    spend: int

    @property
    def total(self) -> int:
        return self.transport + self.last_leg + self.stay + self.spend


def _require(trip: TripInputs) -> None:
    missing = [f for f in ("nights", "adults", "modes") if not getattr(trip, f)]
    if missing:
        raise ValueError(f"can't price a trip without {', '.join(missing)}")


def estimate(trip: TripInputs, origin: Origin, dest: Destination, band: Band = "budget") -> Estimate | None:
    """The cheapest plausible trip in this band, or None if no allowed mode reaches `dest`.

    None is different from "too expensive": the island can't be reached by bus
    at any price, so feasibility drops it rather than showing a made-up fare.
    """
    _require(trip)
    modes = [m for m in modes_available(origin, dest) if m in trip.modes]
    if not modes:
        return None
    km = distance_km(origin, dest)
    fares = {m: round_trip_estimate(m, km, trip.travellers, band) for m in modes}
    legs = {m: last_leg_estimate(m, dest, trip.travellers, band) for m in modes}
    # Cheapest door to door: a cheap flight with a long drive at the end can
    # lose to a train that stops in town.
    mode = min(modes, key=lambda m: fares[m] + legs[m])
    rooms = math.ceil(trip.adults / 2)   # two adults a room; children share
    return Estimate(
        mode=mode,
        transport=fares[mode],
        last_leg=legs[mode],
        stay=trip.nights * rooms * getattr(dest, f"hotel_{band}_inr"),
        spend=(trip.nights + 1) * trip.travellers * dest.daily_spend_inr,
    )


def cost_floor(trip: TripInputs, origin: Origin, dest: Destination) -> int | None:
    """LLD.md's floor: the cheapest plausible total, or None if `dest` can't be reached."""
    e = estimate(trip, origin, dest, "budget")
    return e.total if e else None


def daily_spend_items(trip: TripInputs, dest: Destination) -> list[PricedItem]:
    """Food and local transport for each day of the trip (nights + 1 days), as estimates."""
    _require(trip)
    per_day = trip.travellers * dest.daily_spend_inr
    food = round(per_day * FOOD_SHARE)
    items = []
    for day in range(1, trip.nights + 2):
        items.append(PricedItem(kind="food", label="Food", day=day, amount_inr=food,
                                source="estimate", is_estimate=True))
        items.append(PricedItem(kind="local", label="Local transport", day=day,
                                amount_inr=per_day - food, source="estimate", is_estimate=True))
    return items
