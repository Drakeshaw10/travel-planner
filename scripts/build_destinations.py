"""Build planner/data/destinations.csv from free public data sources.

    uv run python -m scripts.build_destinations --only gokarna --dry-run   # one place, nothing written
    uv run python -m scripts.build_destinations --dry-run                  # all places, report only
    uv run python -m scripts.build_destinations                            # write the CSV + report
    uv run python -m scripts.build_destinations --offline                  # cached responses only, no network

Every response is cached in planner/data/sources/cache/ (gitignored), so after
the first run a rebuild costs no API quota. Needs GEOAPIFY_KEY in
.streamlit/secrets.toml; every other source is free and keyless.
"""

import argparse
import sys
import tomllib
from datetime import date
from pathlib import Path

from scripts.destinations import build, sources
from scripts.destinations.http import CachedHttp

ROOT = Path(__file__).resolve().parent.parent


class LiveFetcher:
    """The real Fetcher: each method calls one source through the cache."""

    def __init__(self, http: CachedHttp, geoapify_key: str, today: date):
        self.http, self.key, self.today = http, geoapify_key, today

    def wiki(self, title):
        return sources.wiki_place(self.http, title)

    def views(self, canonical_title):
        return sources.pageviews_last_12_months(self.http, canonical_title, self.today)

    def weather(self, lat, lon):
        return sources.daily_weather(self.http, lat, lon)

    def counts(self, lat, lon):
        return sources.place_counts(self.http, self.key, lat, lon)

    def airports(self):
        return sources.airports(self.http)

    def stations(self):
        return sources.stations(self.http)

    def road_km(self, start, end):
        return sources.road_km(self.http, self.key, start, end)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build destinations.csv from public data.")
    parser.add_argument("--offline", action="store_true", help="use cached responses only")
    parser.add_argument("--dry-run", action="store_true", help="don't overwrite destinations.csv")
    parser.add_argument("--only", help="build a single destination id (implies --dry-run)")
    args = parser.parse_args(argv)

    # This machine's network intercepts TLS; use the Windows certificate store
    # (the same fix as uv --system-certs and git's schannel backend).
    import truststore
    truststore.inject_into_ssl()

    secrets = tomllib.loads((ROOT / ".streamlit" / "secrets.toml").read_text(encoding="utf-8"))
    today = date.today()
    seeds = build.read_csv(build.SOURCES_DIR / "seeds.csv")
    if args.only:
        seeds = [s for s in seeds if s["id"] == args.only]
        if not seeds:
            print(f"no seed with id {args.only!r}", file=sys.stderr)
            return 2
    ids = {s["id"] for s in build.read_csv(build.SOURCES_DIR / "seeds.csv")}
    prices = {r["id"]: r for r in build.read_csv(build.SOURCES_DIR / "price_estimates.csv")}
    overrides = build.read_overrides(build.SOURCES_DIR / "overrides.csv", ids)

    http = CachedHttp(build.SOURCES_DIR / "cache", offline=args.offline)
    fetcher = LiveFetcher(http, secrets["GEOAPIFY_KEY"], today)
    destinations, evidence = build.build(seeds, prices, overrides, fetcher, today)

    old_rows = build.read_csv(build.OUTPUT_CSV) if build.OUTPUT_CSV.exists() else []
    diffs = build.changes(old_rows, destinations)
    text = build.report(destinations, evidence, diffs, today)
    if args.only or args.dry_run:
        print(text)
    else:
        build.write_csv(destinations)
        build.REPORT_MD.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {build.OUTPUT_CSV.relative_to(ROOT)} ({len(destinations)} rows) "
              f"and {build.REPORT_MD.relative_to(ROOT)}")
    print(f"network requests made: {http.requests_made} (the rest came from the cache)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
