"""Rules that turn raw source data into destinations.csv columns.

Every judgement the build makes lives here as a named threshold with its
reason, so it can be read, tested and tuned, and the same inputs always give
the same output. These are plain functions with no network access; the tests
call them with made-up inputs.

Where a rule is wrong for one place, fix it with an override (see
planner/data/sources/overrides.csv), not by bending the rule.
"""

import re
from dataclasses import dataclass
from statistics import mean

from planner.geo import route_km, straight_km
from scripts.destinations.sources import Airport, Station

# --- Climate -----------------------------------------------------------------


@dataclass(frozen=True)
class MonthClimate:
    tmax: float      # average daily high, deg C
    tmin: float      # average daily low, deg C
    rain_mm: float   # average total rain for the month


def monthly_climate(daily: dict) -> list[MonthClimate]:
    """Average Open-Meteo's daily rows into 12 months (index 0 = January).

    Rain is summed within each month of each year, then averaged across years,
    so it is "rain in a typical January", not "rain on a typical day".
    """
    d = daily["daily"]
    tmax, tmin, rain = {}, {}, {}
    for day, hi, lo, mm in zip(d["time"], d["temperature_2m_max"], d["temperature_2m_min"],
                               d["precipitation_sum"]):
        if hi is None or lo is None:
            continue
        year, month = int(day[:4]), int(day[5:7])
        tmax.setdefault(month, []).append(hi)
        tmin.setdefault(month, []).append(lo)
        rain.setdefault((year, month), 0.0)
        rain[(year, month)] += mm or 0.0
    return [
        MonthClimate(
            tmax=round(mean(tmax[m]), 1),
            tmin=round(mean(tmin[m]), 1),
            rain_mm=round(mean(v for (y, mm_), v in rain.items() if mm_ == m), 1),
        )
        for m in range(1, 13)
    ]


# A month is pleasant for sightseeing when days are neither cold nor hot and
# it isn't the heart of the monsoon. The low end is 12 deg C, not 15: a crisp
# winter day is the season in hill towns (Darjeeling's Nov-Dec highs are 12-15),
# and below 12 most days are properly cold.
PLEASANT_TMAX = (12.0, 34.0)
PLEASANT_RAIN_MM = 150.0


def best_months(climate: list[MonthClimate]) -> list[int]:
    good = [i + 1 for i, c in enumerate(climate)
            if PLEASANT_TMAX[0] <= c.tmax <= PLEASANT_TMAX[1] and c.rain_mm < PLEASANT_RAIN_MM]
    if good:
        return good
    # Nowhere is never worth visiting: fall back to the 3 least-bad months,
    # scored by distance from a comfortable 26 deg C plus a rain penalty.
    score = sorted(range(12), key=lambda i: abs(climate[i].tmax - 26) + climate[i].rain_mm / 50)
    return sorted(i + 1 for i in score[:3])


HEAT_TMAX = 37.0       # the hottest month's average high reaches this
COLD_TMIN = 3.0        # the coldest month's average low drops to this
HEAVY_RAIN_MM = 600.0  # the wettest month gets this much rain
DESERT_RAIN_MM = 400.0 # yearly rain below this


def annual_rain(climate: list[MonthClimate]) -> float:
    return sum(c.rain_mm for c in climate)


# --- Getting there -----------------------------------------------------------

STATION_RADIUS_KM = 60   # further than this, the train isn't a practical way in
MIN_TRAINS = 10          # fewer stopping trains than this isn't worth sending people to
LONG_DRIVE_KM = 120      # road distance from the airport that counts as a long drive


def nearest_airport(lat: float, lon: float, airports: list[Airport]) -> tuple[Airport, float]:
    """The closest airport with scheduled flights, and the road distance to it."""
    best = min(airports, key=lambda a: straight_km(lat, lon, a.lat, a.lon))
    return best, route_km(lat, lon, best.lat, best.lon)


def best_station(lat: float, lon: float, stations: list[Station]) -> Station | None:
    """The nearest station within STATION_RADIUS_KM with at least MIN_TRAINS stopping trains.

    The nearest station alone may be a halt with two trains a day, so a small
    floor filters those out. Preferring the *busiest* station (the earlier
    rule) sent people to far-off junctions: Varkala to Kollam, Lonavala to
    Pune, Alappuzha to Kayamkulam, when the town's own station has plenty of
    trains. Train counts only mean something because sources.stopping_trains()
    leaves out trains that pass without stopping.
    """
    nearby = [(straight_km(lat, lon, s.lat, s.lon), s) for s in stations if s.trains >= MIN_TRAINS]
    nearby = [(km, s) for km, s in nearby if km <= STATION_RADIUS_KM]
    if not nearby:
        return None
    return min(nearby, key=lambda pair: pair[0])[1]


# --- Crowds ------------------------------------------------------------------


def crowd_levels(views: dict[str, int]) -> dict[str, int]:
    """Wikipedia page views ranked into 1 (least visited) to 5 (most), by quintile.

    Page views are a stand-in for how popular, and so how crowded, a place is.
    Ranking only compares the destinations with each other, which is all the
    scorer needs.
    """
    ranked = sorted(views, key=lambda k: views[k])
    n = len(ranked)
    return {key: 1 + (5 * i) // n for i, key in enumerate(ranked)} if n else {}


# --- Tags --------------------------------------------------------------------
# Counts come from sources.PLACE_GROUPS (places of each kind within a radius).

BEACHES_FOR_BEACH = 2
HILL_ELEVATION_M = 1000          # high enough on its own
FOOTHILL_ELEVATION_M = 500       # needs peaks around it too
PEAKS_FOR_FOOTHILLS = 5
FORESTS_FOR_FOREST = 10
PARKS_FOR_FOREST = 2
HERITAGE_FOR_HERITAGE = 4       # named historic sites (sources.NAMED_ONLY); Mysuru has 4
# Restaurants within 10 km (the query allows 500). OSM is sparse in India, so
# even Jaipur shows only 185; busy small towns like Varkala show 100-125.
# Places of worship aren't used: at the query's limit of 100 they said nothing.
CITY_RESTAURANTS = 150


def settings(counts: dict[str, int], elevation_m: float, climate: list[MonthClimate]) -> list[str]:
    tags = []
    if counts["beach"] >= BEACHES_FOR_BEACH:
        tags.append("beach")
    if elevation_m >= HILL_ELEVATION_M or (
            elevation_m >= FOOTHILL_ELEVATION_M and counts["peaks"] >= PEAKS_FOR_FOOTHILLS):
        tags.append("hills")
    if counts["forest"] >= FORESTS_FOR_FOREST or counts["parks"] >= PARKS_FOR_FOREST:
        tags.append("forest")
    if annual_rain(climate) < DESERT_RAIN_MM:
        tags.append("desert")
    if counts["heritage"] >= HERITAGE_FOR_HERITAGE:
        tags.append("heritage")
    if counts["food"] >= CITY_RESTAURANTS:
        tags.append("city")
    # "backwaters" has no reliable map signal: it comes from overrides only.
    return tags


RESTAURANTS_FOR_FOOD = 30
WORSHIP_FOR_TEMPLES = 20
BARS_FOR_NIGHTLIFE = 10       # resort bars alone reach 7-9 (Kumarakom, Varkala); real nightlife is 13+
PEAKS_FOR_TREKKING = 3
SPAS_FOR_WELLNESS = 3
SCENIC = {"beach", "hills", "desert", "backwaters", "heritage", "forest"}


def interests(counts: dict[str, int], place_settings: list[str]) -> list[str]:
    tags = []
    if counts["food"] >= RESTAURANTS_FOR_FOOD:
        tags.append("food")
    if counts["worship"] >= WORSHIP_FOR_TEMPLES:
        tags.append("temples")
    # Follows the setting, so a heritage override also brings the interest.
    if "heritage" in place_settings:
        tags.append("history")
    if counts["nightlife"] >= BARS_FOR_NIGHTLIFE:
        tags.append("nightlife")
    if counts["parks"] >= 1:
        tags.append("wildlife")
    if "hills" in place_settings or counts["peaks"] >= PEAKS_FOR_TREKKING:
        tags.append("trekking")
    if "beach" in place_settings:
        tags.append("water sports")
    if SCENIC & set(place_settings):
        tags.append("photography")
    if counts["spa"] >= SPAS_FOR_WELLNESS:
        tags.append("wellness")
    return tags


# Spiritual comes from Wikipedia's opening paragraph only. Counting places of
# worship can't tell a pilgrimage town from a big one: at the query's limit of
# 100, Goa, Jaipur and Agra all looked spiritual. Places the wording misses
# (Amritsar, McLeod Ganj, Leh) get an override.
SPIRITUAL_WORDS = re.compile(r"\b(pilgrim\w*|holy|holiest|sacred|temple town|spiritual|monaster\w*|ashram\w*)\b",
                             re.IGNORECASE)


def is_spiritual(wiki_text: str) -> bool:
    return bool(SPIRITUAL_WORDS.search(wiki_text))


# Adventurous needs terrain or wildlife that the trip is *about*, not just one
# nearby park or a beach: the earlier rule tagged 37 of 40 places.
PEAKS_FOR_ADVENTURE = 10      # real mountain country (Munnar 24, Manali 27); Shimla's 9 isn't
HIGH_ALTITUDE_M = 2500        # high-altitude trips (Leh) are adventures by themselves
ADVENTURE_WORDS = re.compile(r"\b(national park|tiger reserve|trek\w*|raft\w*|paraglid\w*|safari\w*|scuba)\b",
                             re.IGNORECASE)


def moods(counts: dict[str, int], place_settings: list[str], crowd: int,
          wiki_text: str = "", elevation_m: float = 0.0) -> list[str]:
    """Moods are judgements, so they follow from the other tags by stated rules."""
    tags = []
    # Calm = few visitors and no urban or party buzz. The old rule also called
    # any nature place calm, which made 30 of 40 places calm.
    if crowd <= 3 and "city" not in place_settings and counts["nightlife"] < BARS_FOR_NIGHTLIFE:
        tags.append("calm")
    if ("desert" in place_settings or counts["peaks"] >= PEAKS_FOR_ADVENTURE
            or elevation_m >= HIGH_ALTITUDE_M or ADVENTURE_WORDS.search(wiki_text)):
        tags.append("adventurous")
    if {"beach", "hills", "backwaters", "desert"} & set(place_settings):
        tags.append("romantic")
    if counts["nightlife"] >= BARS_FOR_NIGHTLIFE or "city" in place_settings:
        tags.append("social")
    if is_spiritual(wiki_text):
        tags.append("spiritual")
    return tags or ["calm"]


def avoid_tags(climate: list[MonthClimate], crowd: int, airport_road_km: float) -> list[str]:
    tags = []
    if crowd >= 4:
        tags.append("crowds")
    if airport_road_km >= LONG_DRIVE_KM:
        tags.append("long drives")
    if max(c.tmax for c in climate) >= HEAT_TMAX:
        tags.append("heat")
    if min(c.tmin for c in climate) <= COLD_TMIN:
        tags.append("cold")
    if max(c.rain_mm for c in climate) >= HEAVY_RAIN_MM:
        tags.append("rain")
    return tags
