"""Read the hand-edited reference tables in planner/data/.

The CSVs are the source of truth (planner/data/README.md). This module turns
them into validated objects; a bad row raises with the file, line and field,
so a typo is caught by the tests instead of surfacing as a wrong price.

Destinations and origins are also copied into Neon (scripts/load_destinations.py)
as LLD.md describes; the fare tables are only ever read from here.
"""

import csv
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from pydantic import ValidationError

from planner.models import Destination, Origin

DATA_DIR = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Fare:
    """One row of a per-km fare table (train_fares.csv, bus_fares.csv)."""

    kind: str            # train class or bus type
    inr_per_km: float
    min_inr: int


@dataclass(frozen=True)
class FlightBand:
    """One row of flight_bands.csv: flights up to `max_km` cost about `one_way_inr`."""

    max_km: int
    one_way_inr: int


def _rows(name: str) -> list[tuple[int, dict]]:
    """(line number, row) pairs; line numbers match a text editor's (header = 1)."""
    with open(DATA_DIR / name, newline="", encoding="utf-8") as f:
        return list(enumerate(csv.DictReader(f), start=2))


def _validated(name: str, model):
    items = []
    for line, row in _rows(name):
        try:
            items.append(model.model_validate(row))
        except ValidationError as e:
            raise ValueError(f"{name} line {line}: {e}") from e
    return items


# @cache: the files don't change while the app runs, so read and validate them
# once per process. (Not st.cache_resource: this module has no Streamlit
# dependency, so scripts and tests can use it too.)

@cache
def destinations() -> tuple[Destination, ...]:
    return tuple(_validated("destinations.csv", Destination))


@cache
def origins() -> tuple[Origin, ...]:
    return tuple(_validated("origins.csv", Origin))


@cache
def train_fares() -> dict[str, Fare]:
    return {r["class"]: Fare(r["class"], float(r["inr_per_km"]), int(r["min_inr"]))
            for _, r in _rows("train_fares.csv")}


@cache
def bus_fares() -> dict[str, Fare]:
    return {r["type"]: Fare(r["type"], float(r["inr_per_km"]), int(r["min_inr"]))
            for _, r in _rows("bus_fares.csv")}


@cache
def flight_bands() -> tuple[FlightBand, ...]:
    bands = [FlightBand(int(r["max_km"]), int(r["one_way_inr"])) for _, r in _rows("flight_bands.csv")]
    return tuple(sorted(bands, key=lambda b: b.max_km))


def find_origin(name: str | None, rows: Sequence[Origin] | None = None) -> Origin | None:
    """Match the user's free-text origin ("Bangalore", " pune ") to an Origin row.

    Compares lower-cased names and aliases exactly. A fuzzy match could quietly
    pick the wrong city, and a wrong origin means every price is wrong, so an
    unknown city returns None and the caller asks the user instead.

    `rows` lets the graph nodes search the origins they were given (Neon in
    the app, the CSV in tests); it defaults to origins.csv.
    """
    if not name:
        return None
    wanted = name.strip().lower()
    for origin in (origins() if rows is None else rows):
        if wanted == origin.city.lower() or wanted in origin.aliases:
            return origin
    return None
