"""Copy destinations.csv and origins.csv into Neon (LLD.md, "Database schema").

    uv run python -m scripts.load_destinations             # create tables if missing, then sync
    uv run python -m scripts.load_destinations --dry-run   # do everything, then roll back
    uv run python -m scripts.load_destinations --secret DATABASE_URL_MAIN   # the Neon main branch

Run it after rebuilding or editing the CSVs, once per Neon branch (the local
DATABASE_URL points at `dev`; `main` is the deployed app's). The CSVs in git
stay the source of truth: rows are validated by planner.reference first, then
upserted, and rows whose id is no longer in the CSV are deleted, so the table
always matches the file exactly.
"""

import argparse
import sys
import tomllib
from pathlib import Path

import psycopg

from planner import reference
from planner.models import Destination, Origin

ROOT = Path(__file__).resolve().parent.parent

# LLD.md's tables plus columns added in Phase 4: road_access (false for
# islands, so no bus fare is offered), origin aliases ("bombay"), and the
# airport and station road distances (the last leg, priced by planner/pricing.py).
# `if not exists` makes the script safe to run again; it never changes an
# existing table, so a later column change needs its own `alter table`.
SCHEMA = """
create table if not exists destinations (
  id                text primary key,
  name              text not null,
  state             text not null,
  lat               double precision not null,
  lon               double precision not null,
  settings          text[] not null,
  moods             text[] not null,
  interests         text[] not null,
  tags_avoid        text[] not null default '{}',
  best_months       smallint[] not null,
  crowd_level       smallint not null check (crowd_level between 1 and 5),
  airport_iata      text,
  station_code      text,
  road_access       boolean not null default true,
  airport_road_km   int not null,
  station_road_km   int,
  hotel_budget_inr  int not null,
  hotel_mid_inr     int not null,
  hotel_upscale_inr int not null,
  daily_spend_inr   int not null,
  updated_on        date not null
);

create table if not exists origins (
  city          text primary key,
  state         text not null,
  lat           double precision not null,
  lon           double precision not null,
  airport_iata  text,
  station_code  text,
  aliases       text[] not null default '{}'
);

-- Added 2026-10-22, after the table was first created on Neon `dev`: the last
-- leg by road. `if not exists` makes this a no-op on a table created above.
-- No `not null` here: existing rows have no value until the upsert fills them,
-- and the model (planner.models.Destination) already rejects a missing one.
alter table destinations add column if not exists airport_road_km int;
alter table destinations add column if not exists station_road_km int;
"""


def destination_row(d: Destination) -> dict:
    """One destinations row. model_dump() gives Python lists, which psycopg sends as arrays."""
    return d.model_dump()


def origin_row(o: Origin) -> dict:
    return o.model_dump()


def _upsert_sql(table: str, key: str, columns: list[str]) -> str:
    """insert ... on conflict (key) do update: insert new rows, overwrite changed ones."""
    names = ", ".join(columns)
    values = ", ".join(f"%({c})s" for c in columns)
    updates = ", ".join(f"{c} = excluded.{c}" for c in columns if c != key)
    return f"insert into {table} ({names}) values ({values}) on conflict ({key}) do update set {updates}"


def _sync(cur: psycopg.Cursor, table: str, key: str, rows: list[dict]) -> int:
    """Upsert `rows` and delete every other row. Returns how many were deleted."""
    cur.executemany(_upsert_sql(table, key, list(rows[0])), rows)
    # `<> all(array)` = "not in this list". A plain `not in %s` can't take a list in psycopg 3.
    cur.execute(f"delete from {table} where {key} <> all(%s)", ([r[key] for r in rows],))
    return cur.rowcount


def load(conn: psycopg.Connection, destinations, origins) -> dict[str, tuple[int, int]]:
    """Create the tables if needed and sync both. Returns {table: (rows now, rows deleted)}.

    Doesn't commit: the caller decides, so --dry-run and the tests can roll back.
    """
    dest_rows = [destination_row(d) for d in destinations]
    origin_rows = [origin_row(o) for o in origins]
    with conn.cursor() as cur:
        cur.execute(SCHEMA)
        return {
            "destinations": (len(dest_rows), _sync(cur, "destinations", "id", dest_rows)),
            "origins": (len(origin_rows), _sync(cur, "origins", "city", origin_rows)),
        }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Copy destinations and origins into Neon.")
    parser.add_argument("--dry-run", action="store_true", help="roll back instead of committing")
    # The local DATABASE_URL is the Neon `dev` branch. To load another branch
    # (the deployed app's `main`), put its connection string in secrets.toml
    # under another name and pass that name, so it never goes on a command line.
    parser.add_argument("--secret", default="DATABASE_URL",
                        help="secrets.toml key holding the connection string (default: DATABASE_URL)")
    args = parser.parse_args(argv)

    # Validate first: a bad CSV row stops here, before touching the database.
    destinations, origins = reference.destinations(), reference.origins()

    secrets = tomllib.loads((ROOT / ".streamlit" / "secrets.toml").read_text(encoding="utf-8"))
    # prepare_threshold=None: Neon's pooled endpoint (PgBouncer) can't keep
    # server-side prepared statements, the same reason as in planner/db.py.
    if args.secret not in secrets:
        print(f"{args.secret} is not in .streamlit/secrets.toml", file=sys.stderr)
        return 2
    with psycopg.connect(secrets[args.secret], prepare_threshold=None) as conn:
        # One transaction: either both tables match the CSVs, or nothing changed.
        with conn.transaction() as tx:
            result = load(conn, destinations, origins)
            if args.dry_run:
                raise psycopg.Rollback(tx)  # leaves the block quietly, undoing everything

    for table, (now, deleted) in result.items():
        print(f"{table}: {now} rows upserted, {deleted} stale rows deleted")
    print("dry run: rolled back, nothing changed" if args.dry_run else "committed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
