"""One function per external data source. Each fetches through CachedHttp and
returns plain Python values; no rules or decisions live here (see rules.py).

Sources, terms and costs (checked 2026-10-09, see Docs/Worklog.md):
- Wikipedia REST page summary: coordinates + canonical title. Free, no key.
- Wikimedia pageviews: popularity proxy for crowd level. Free, no key.
- Open-Meteo historical archive (ERA5): daily weather -> monthly climate, plus
  elevation. Free, no key, non-commercial.
- Geoapify Places: how many beaches, forests, temples, restaurants... are near
  a place. Needs GEOAPIFY_KEY; free plan 3,000 credits/day, 1 credit per 20
  places returned. Data (c) OpenStreetMap contributors, ODbL.
- OurAirports airports.csv: public domain.
- datameet/railways stations.json + schedules.json: CC0 (collected ~2016).
"""

import csv
import io
from dataclasses import dataclass
from datetime import date
from urllib.parse import quote

from scripts.destinations.http import CachedHttp

WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
PAGEVIEWS = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
             "en.wikipedia.org/all-access/user/{title}/monthly/{start}/{end}")
OPEN_METEO_ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
GEOAPIFY_PLACES = "https://api.geoapify.com/v2/places"
OURAIRPORTS_CSV = "https://davidmegginson.github.io/ourairports-data/airports.csv"
DATAMEET_STATIONS = "https://raw.githubusercontent.com/datameet/railways/master/stations.json"
DATAMEET_SCHEDULES = "https://raw.githubusercontent.com/datameet/railways/master/schedules.json"

# Five full years give stable monthly averages. Open-Meteo counts long ranges as
# several calls (about one per 2 weeks of data per 10 variables), so five years
# x 3 variables is ~39 calls per place: within its non-commercial limits of
# 600 per minute and 10,000 per day, if requests are spaced out (OPEN_METEO_PACE).
CLIMATE_YEARS = (2020, 2024)
OPEN_METEO_PACE = 4.0  # seconds between requests

# Geoapify queries: group name -> (categories, radius km, max places counted).
# Counting stops at the limit, which is enough for the thresholds in rules.py
# and caps the cost: at most sum(limit)/20 = 29 credits per destination.
PLACE_GROUPS = {
    "beach": ("beach", 15, 50),
    "forest": ("natural.forest", 20, 50),
    "parks": ("national_park,natural.protected_area", 20, 20),
    "peaks": ("natural.mountain.peak", 20, 50),
    # Geoapify's "heritage" needs an OSM heritage=* tag, which few Indian sites
    # have (Mysuru: 1). Historic buildings and ruins catch palaces and old towns.
    "heritage": ("heritage,building.historic,tourism.sights.fort,tourism.sights.castle,"
                 "tourism.sights.archaeological_site,tourism.sights.ruines", 15, 100),
    "worship": ("religion.place_of_worship", 10, 100),
    # 500 (Geoapify's maximum) so a real city stands out: at 100, every busy
    # town hit the limit and counted as a city.
    "food": ("catering.restaurant", 10, 500),
    "nightlife": ("catering.bar,catering.pub,adult.nightclub", 10, 50),
    "spa": ("leisure.spa", 15, 20),
}
# Groups where only named places count. building.historic returns many
# unnamed houses (Kumarakom: 11 of 19), and a site worth visiting has a name.
NAMED_ONLY = {"heritage"}


@dataclass(frozen=True)
class WikiPlace:
    title: str           # canonical title (redirects resolved), needed for pageviews
    lat: float | None
    lon: float | None
    description: str
    extract: str = ""     # the article's opening paragraph


@dataclass(frozen=True)
class Airport:
    iata: str
    name: str
    lat: float
    lon: float


@dataclass(frozen=True)
class Station:
    code: str
    name: str
    lat: float
    lon: float
    trains: int          # distinct trains that stop here: how useful the station is


def wiki_place(http: CachedHttp, title: str) -> WikiPlace:
    data = http.get_json(WIKI_SUMMARY.format(title=quote(title.replace(" ", "_"), safe="")))
    coords = data.get("coordinates") or {}
    return WikiPlace(
        title=data.get("titles", {}).get("canonical", title.replace(" ", "_")),
        lat=coords.get("lat"),
        lon=coords.get("lon"),
        description=data.get("description", ""),
        extract=data.get("extract", ""),
    )


def pageviews_last_12_months(http: CachedHttp, canonical_title: str, today: date) -> int:
    """User (not bot) page views over the 12 complete months before `today`."""
    end = date(today.year, today.month, 1)
    start = date(end.year - 1, end.month, 1)
    url = PAGEVIEWS.format(title=quote(canonical_title, safe=""),
                           start=start.strftime("%Y%m%d00"), end=end.strftime("%Y%m%d00"))
    data = http.get_json(url)
    return sum(item["views"] for item in data.get("items", []))


def daily_weather(http: CachedHttp, lat: float, lon: float) -> dict:
    """Ten years of daily max/min temperature and rain, plus the grid elevation."""
    return http.get_json(OPEN_METEO_ARCHIVE, {
        "latitude": round(lat, 3), "longitude": round(lon, 3),
        "start_date": f"{CLIMATE_YEARS[0]}-01-01", "end_date": f"{CLIMATE_YEARS[1]}-12-31",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "Asia/Kolkata",
    }, pace=OPEN_METEO_PACE)


def place_counts(http: CachedHttp, api_key: str, lat: float, lon: float) -> dict[str, int]:
    counts = {}
    for group, (categories, radius_km, limit) in PLACE_GROUPS.items():
        data = http.get_json(GEOAPIFY_PLACES, {
            "categories": categories,
            "filter": f"circle:{lon},{lat},{radius_km * 1000}",  # Geoapify wants lon first
            "limit": limit,
            "apiKey": api_key,
        })
        features = data.get("features", [])
        if group in NAMED_ONLY:
            features = [f for f in features if f["properties"].get("name")]
        counts[group] = len(features)
    return counts


def airports(http: CachedHttp) -> list[Airport]:
    """Indian airports with an IATA code and scheduled passenger flights."""
    rows = csv.DictReader(io.StringIO(http.get_text(OURAIRPORTS_CSV)))
    return [
        Airport(r["iata_code"], r["name"], float(r["latitude_deg"]), float(r["longitude_deg"]))
        for r in rows
        if r["iso_country"] == "IN" and r["iata_code"] and r["scheduled_service"] == "yes"
    ]


def stopping_trains(schedule: list[dict]) -> dict[str, set]:
    """Station code -> the trains that really stop there.

    The datameet schedules also list every station a train passes without
    stopping, with arrival == departure (Rangapani: 121 such rows, 2 real
    stops). Counting those made every station on a busy line look busy. A
    terminus has "None" on one side, which still differs, so it counts.
    """
    trains_at: dict[str, set] = {}
    for stop in schedule:
        if stop["arrival"] != stop["departure"]:
            trains_at.setdefault(stop["station_code"], set()).add(stop["train_number"])
    return trains_at


def stations(http: CachedHttp) -> list[Station]:
    """Railway stations with coordinates, each with the number of trains stopping there."""
    trains_at = stopping_trains(http.get_json(DATAMEET_SCHEDULES))
    result = []
    for feature in http.get_json(DATAMEET_STATIONS)["features"]:
        geometry, props = feature.get("geometry"), feature["properties"]
        if not geometry:  # some stations have no coordinates
            continue
        lon, lat = geometry["coordinates"]
        result.append(Station(props["code"], props.get("name", ""), lat, lon,
                              len(trains_at.get(props["code"], ()))))
    return result
