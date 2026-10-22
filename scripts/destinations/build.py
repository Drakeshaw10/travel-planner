"""Assemble destinations.csv from the seed list, the sources and the rules.

Inputs (all hand-maintained, in planner/data/sources/):
- seeds.csv            which places to include, and their Wikipedia article
- price_estimates.csv  hotel bands and daily spend (estimates until SerpApi)
- overrides.csv        deliberate exceptions to the rules, each with a reason

Output: planner/data/destinations.csv, validated by planner.models.Destination,
plus build_report.md showing the evidence behind every row so it can be reviewed.
"""

import csv
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Protocol

from pydantic import ValidationError

from planner.models import Destination
from scripts.destinations import rules
from scripts.destinations.sources import Airport, Station, WikiPlace

SOURCES_DIR = Path(__file__).resolve().parents[2] / "planner" / "data" / "sources"
OUTPUT_CSV = SOURCES_DIR.parent / "destinations.csv"
REPORT_MD = SOURCES_DIR / "build_report.md"
COLUMNS = list(Destination.model_fields)
LIST_COLUMNS = {"settings", "moods", "interests", "tags_avoid", "best_months"}

# Overrides are applied in stages, so later rules see earlier corrections:
# a better location changes every fetch, and an added setting ("backwaters")
# should change the interests and moods derived from it.
LOCATION_COLUMNS = {"lat", "lon"}
# station_code is early so the road distance is measured from the station
# actually used (Darjeeling's override NJP, not the rule's pick).
EARLY_COLUMNS = {"settings", "crowd_level", "airport_iata", "station_code"}
# Road distances are measured after the airport and station are settled; an
# override (a ferry crossing that no road router knows) replaces them.
ROAD_COLUMNS = {"airport_road_km", "station_road_km"}


class Fetcher(Protocol):
    """Everything the build needs from outside. The real one calls the APIs
    (scripts/build_destinations.py); tests pass a fake one."""

    def wiki(self, title: str) -> WikiPlace: ...
    def views(self, canonical_title: str) -> int: ...
    def weather(self, lat: float, lon: float) -> dict: ...
    def counts(self, lat: float, lon: float) -> dict[str, int]: ...
    def airports(self) -> list[Airport]: ...
    def stations(self) -> list[Station]: ...
    def road_km(self, start: tuple[float, float], end: tuple[float, float]) -> float | None: ...


@dataclass
class Override:
    column: str      # a Destination field, optionally ending in "+" (add) or "-" (remove)
    value: str
    reason: str


@dataclass
class Evidence:
    """The raw facts behind one row, written to the report for review."""

    wiki_title: str = ""
    wiki_text: str = ""
    elevation_m: float = 0.0
    annual_rain_mm: float = 0.0
    counts: dict = field(default_factory=dict)
    views: int = 0
    airport: str = ""
    airport_road_km: float = 0.0
    station: str = ""
    overrides: list = field(default_factory=list)


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_overrides(path: Path, known_ids: set[str]) -> dict[str, list[Override]]:
    result: dict[str, list[Override]] = {}
    for line, row in enumerate(read_csv(path), start=2):
        column = row["column"].rstrip("+-")
        if row["id"] not in known_ids:
            raise ValueError(f"overrides.csv line {line}: unknown id {row['id']!r}")
        if column not in COLUMNS:
            raise ValueError(f"overrides.csv line {line}: unknown column {row['column']!r}")
        if not row.get("reason", "").strip():
            raise ValueError(f"overrides.csv line {line}: every override needs a reason")
        result.setdefault(row["id"], []).append(Override(row["column"], row["value"], row["reason"]))
    return result


def apply(row: dict, overrides: list[Override], columns: set[str] | None = None) -> None:
    """Apply the overrides for `columns` (all if None) to `row`, in place."""
    for o in overrides:
        column = o.column.rstrip("+-")
        if columns is not None and column not in columns:
            continue
        if o.column.endswith("+"):
            row[column] = [*row[column], *[v for v in o.value.split("|") if v not in row[column]]]
        elif o.column.endswith("-"):
            row[column] = [v for v in row[column] if v not in o.value.split("|")]
        elif column in LIST_COLUMNS:
            row[column] = [v for v in o.value.split("|") if v]
        else:
            row[column] = o.value


def build(seeds: list[dict], prices: dict[str, dict], overrides: dict[str, list[Override]],
          fetch: Fetcher, today: date) -> tuple[list[Destination], dict[str, Evidence]]:
    missing = [s["id"] for s in seeds if s["id"] not in prices]
    if missing:
        raise ValueError(f"price_estimates.csv has no row for: {missing}")

    rows: dict[str, dict] = {}
    evidence: dict[str, Evidence] = {}
    climates: dict[str, list[rules.MonthClimate]] = {}
    counts: dict[str, dict[str, int]] = {}
    views: dict[str, int] = {}

    # 1. Locate each place and gather its raw facts.
    for seed in seeds:
        sid, ov = seed["id"], overrides.get(seed["id"], [])
        wiki = fetch.wiki(seed["wikipedia"])
        row = {"id": sid, "name": seed["name"], "state": seed["state"],
               "lat": wiki.lat, "lon": wiki.lon}
        apply(row, ov, LOCATION_COLUMNS)
        if row["lat"] is None or row["lon"] is None:
            raise ValueError(f"{sid}: Wikipedia has no coordinates; add lat/lon overrides")
        lat, lon = float(row["lat"]), float(row["lon"])
        row["lat"], row["lon"] = round(lat, 3), round(lon, 3)

        weather = fetch.weather(lat, lon)
        climates[sid] = rules.monthly_climate(weather)
        counts[sid] = fetch.counts(lat, lon)
        views[sid] = fetch.views(wiki.title)
        evidence[sid] = Evidence(
            wiki_title=wiki.title, wiki_text=f"{wiki.description}. {wiki.extract}", elevation_m=weather.get("elevation", 0.0),
            annual_rain_mm=round(rules.annual_rain(climates[sid])),
            counts=counts[sid], views=views[sid],
            overrides=[f"{o.column} = {o.value} ({o.reason})" for o in ov])
        rows[sid] = row

    airports, stations = fetch.airports(), fetch.stations()
    crowd = rules.crowd_levels(views)

    # 2. Apply the rules, with early overrides first.
    destinations = []
    errors = []
    for seed in seeds:
        sid, ov, row, ev = seed["id"], overrides.get(seed["id"], []), rows[seed["id"]], evidence[seed["id"]]
        lat, lon, climate = row["lat"], row["lon"], climates[sid]

        airport, _ = rules.nearest_airport(lat, lon, airports)
        station = rules.best_station(lat, lon, stations)
        row.update({
            "settings": rules.settings(counts[sid], ev.elevation_m, climate),
            "crowd_level": crowd[sid],
            "airport_iata": airport.iata,
            "station_code": station.code if station else "",
        })
        apply(row, ov, EARLY_COLUMNS)
        if row["airport_iata"] != airport.iata:
            # A practical-choice override: measure the drive from that airport instead.
            chosen = next((a for a in airports if a.iata == row["airport_iata"]), None)
            if chosen is None:
                errors.append(f"{sid}: override airport {row['airport_iata']} has no scheduled flights in OurAirports")
                continue
            airport = chosen
        if row["station_code"] != (station.code if station else ""):
            station = next((s for s in stations if s.code == row["station_code"]), None)
            if row["station_code"] and station is None:
                errors.append(f"{sid}: override station {row['station_code']} isn't in the datameet stations")
                continue

        # The last leg, by road (Geoapify Routing). It prices the transfer and
        # decides whether flying or the train is practical at all (planner/pricing.py).
        to_here = (lat, lon)
        airport_km = fetch.road_km((airport.lat, airport.lon), to_here)
        station_km = fetch.road_km((station.lat, station.lon), to_here) if station else None
        row["airport_road_km"] = round(airport_km) if airport_km is not None else None
        row["station_road_km"] = round(station_km) if station_km is not None else None
        apply(row, ov, ROAD_COLUMNS)
        if row["airport_road_km"] is None:
            errors.append(f"{sid}: no road from {airport.iata} (an island?); add an airport_road_km "
                          "override with the transfer distance and how it's made")
            continue
        road_km = float(row["airport_road_km"])
        crowd_level = int(row["crowd_level"])

        found_interests = rules.interests(counts[sid], row["settings"])
        row.update({
            "interests": found_interests,
            "moods": rules.moods(counts[sid], row["settings"], crowd_level, ev.wiki_text, ev.elevation_m),
            "tags_avoid": rules.avoid_tags(climate, crowd_level, road_km),
            "best_months": rules.best_months(climate),
            "road_access": "true",
            "updated_on": today.isoformat(),
            **{k: prices[sid][k] for k in ("hotel_budget_inr", "hotel_mid_inr",
                                           "hotel_upscale_inr", "daily_spend_inr")},
        })
        apply(row, ov, set(COLUMNS) - LOCATION_COLUMNS - EARLY_COLUMNS - ROAD_COLUMNS)
        ev.airport, ev.airport_road_km = f"{airport.iata} ({airport.name})", round(road_km)
        ev.station = (f"{station.code} ({station.name}, {station.trains} trains), "
                      f"{row['station_road_km']} km by road" if station else "none within reach")

        try:
            destinations.append(Destination.model_validate(row))
        except ValidationError as e:
            errors.append(f"{sid}: {e}")
    if errors:
        raise ValueError("Some rows are invalid; fix with overrides:\n" + "\n".join(errors))
    return destinations, evidence


def to_csv_row(d: Destination) -> dict:
    data = d.model_dump(mode="json")
    for column in LIST_COLUMNS:
        data[column] = "|".join(str(v) for v in data[column])
    data["station_code"] = data["station_code"] or ""
    data["station_road_km"] = "" if data["station_road_km"] is None else data["station_road_km"]
    data["road_access"] = "true" if d.road_access else "false"
    return data


def write_csv(destinations: list[Destination], path: Path = OUTPUT_CSV) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(to_csv_row(d) for d in destinations)


def changes(old_rows: list[dict], destinations: list[Destination]) -> dict[str, list[str]]:
    """Column-by-column differences from the previous CSV, for review."""
    old = {r["id"]: r for r in old_rows}
    result = {}
    for d in destinations:
        new = to_csv_row(d)
        before = old.get(d.id)
        if before is None:
            result[d.id] = ["new destination"]
            continue
        diffs = [f"{c}: {before.get(c, '')!s} -> {new[c]!s}" for c in COLUMNS
                 if c != "updated_on" and str(before.get(c, "")) != str(new[c])]
        if diffs:
            result[d.id] = diffs
    return result


def report(destinations: list[Destination], evidence: dict[str, Evidence],
           diffs: dict[str, list[str]], today: date) -> str:
    lines = [
        "# Destination build report",
        "",
        f"Built {today.isoformat()} by `scripts/build_destinations.py`. Generated file: do not edit.",
        "Check the evidence behind each row; fix a wrong value with an override "
        "(`overrides.csv`, with a reason), not by editing `destinations.csv`.",
        "",
        "Place counts are within each group's radius (see `PLACE_GROUPS`), from "
        "Geoapify Places; map data (c) OpenStreetMap contributors (ODbL).",
        "",
    ]
    for d in destinations:
        ev = evidence[d.id]
        lines += [
            f"## {d.name} (`{d.id}`)",
            "",
            f"- Wikipedia: {ev.wiki_title}; {ev.views:,} page views in 12 months -> crowd level {d.crowd_level}",
            f"- Elevation {ev.elevation_m:.0f} m; yearly rain {ev.annual_rain_mm:,} mm; best months {d.best_months}",
            f"- Nearby places: {', '.join(f'{k} {v}' for k, v in ev.counts.items())}",
            f"- Airport {ev.airport}, about {ev.airport_road_km} km by road; station {ev.station}",
            f"- Result: settings {d.settings}; moods {d.moods}; interests {d.interests}; avoid {d.tags_avoid}",
        ]
        if m := rules.SPIRITUAL_WORDS.search(ev.wiki_text):
            lines.append(f"- Spiritual: Wikipedia says \"{m.group(0)}\"")
        if ev.overrides:
            lines.append("- Overrides: " + "; ".join(ev.overrides))
        if d.id in diffs:
            lines.append("- Changed from previous CSV: " + "; ".join(diffs[d.id]))
        lines.append("")
    return "\n".join(lines)
