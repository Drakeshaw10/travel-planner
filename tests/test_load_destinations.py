"""scripts/load_destinations.py: offline checks, plus one real load on Neon that rolls back.

The Neon test is skipped by default, like tests/test_integration.py:

    RUN_INTEGRATION=1 uv run pytest tests/test_load_destinations.py -v
"""

import os
import re
import tomllib
from pathlib import Path

import pytest

from planner import reference
from scripts import load_destinations as loader


def table_columns(table: str) -> set[str]:
    """Column names from the `create table` statement in loader.SCHEMA."""
    body = re.search(rf"create table if not exists {table} \((.*?)\n\);", loader.SCHEMA, re.S).group(1)
    return {line.split()[0] for line in body.strip().splitlines()}


def test_rows_match_the_table_columns():
    # If a model gains a field the table lacks (or the reverse), the insert
    # would fail on Neon; this catches it without a database.
    assert set(loader.destination_row(reference.destinations()[0])) == table_columns("destinations")
    assert set(loader.origin_row(reference.origins()[0])) == table_columns("origins")


def test_rows_carry_lists_and_none_as_postgres_needs():
    havelock = next(d for d in reference.destinations() if d.id == "havelock")
    row = loader.destination_row(havelock)
    assert isinstance(row["settings"], list) and isinstance(row["best_months"][0], int)
    assert row["station_code"] is None and row["road_access"] is False


def test_upsert_sql_updates_every_column_but_the_key():
    sql = loader._upsert_sql("origins", "city", ["city", "state", "lat"])
    assert sql == ("insert into origins (city, state, lat) values (%(city)s, %(state)s, %(lat)s) "
                   "on conflict (city) do update set state = excluded.state, lat = excluded.lat")


@pytest.mark.skipif(os.environ.get("RUN_INTEGRATION") != "1", reason="set RUN_INTEGRATION=1 to run")
def test_load_on_neon_then_roll_back():
    import psycopg

    secrets = tomllib.loads((Path(__file__).parent.parent / ".streamlit" / "secrets.toml")
                            .read_text(encoding="utf-8"))
    destinations, origins = reference.destinations(), reference.origins()
    with psycopg.connect(secrets["DATABASE_URL"], prepare_threshold=None) as conn:
        with conn.transaction() as tx:
            # A stale row, as if a destination had been removed from the CSV.
            conn.execute(loader.SCHEMA)
            stale = {**loader.destination_row(destinations[0]), "id": "zz-removed-place"}
            conn.execute(loader._upsert_sql("destinations", "id", list(stale)), stale)

            result = loader.load(conn, destinations, origins)
            assert result["destinations"] == (len(destinations), 1)  # the stale row went
            assert conn.execute("select count(*) from destinations").fetchone()[0] == len(destinations)
            assert conn.execute("select count(*) from origins").fetchone()[0] == len(origins)

            row = conn.execute("select settings, best_months, station_code, road_access "
                               "from destinations where id = 'havelock'").fetchone()
            havelock = next(d for d in destinations if d.id == "havelock")
            assert row == (havelock.settings, havelock.best_months, None, False)

            # Running it again changes nothing and deletes nothing.
            assert loader.load(conn, destinations, origins)["destinations"] == (len(destinations), 0)
            raise psycopg.Rollback(tx)
