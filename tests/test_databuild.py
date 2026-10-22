"""Tests for the destination data build. No network: http uses httpx's
MockTransport, and the whole build runs on a fake Fetcher."""

import json
from datetime import date

import httpx
import pytest

from planner.geo import route_km
from planner.models import Destination
from scripts.destinations import build, rules, sources
from scripts.destinations.http import CachedHttp, OfflineMiss
from scripts.destinations.rules import MonthClimate
from scripts.destinations.sources import Airport, Station, WikiPlace

# --- http cache ----------------------------------------------------------------


def test_cache_fetches_once_and_hides_the_api_key(tmp_path):
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(200, json={"ok": True})

    http = CachedHttp(tmp_path, min_interval=0, client=httpx.Client(transport=httpx.MockTransport(handler)))
    for _ in range(3):
        assert http.get_json("https://api.example/x", {"q": 1, "apiKey": "SECRET"}) == {"ok": True}

    assert len(calls) == 1 and http.requests_made == 1
    files = list(tmp_path.iterdir())
    assert len(files) == 1 and "SECRET" not in files[0].name and "SECRET" not in files[0].read_text()


def test_cache_key_ignores_which_api_key_was_used(tmp_path):
    http = CachedHttp(tmp_path, min_interval=0,
                      client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=1))))
    http.get_json("https://api.example/x", {"apiKey": "old"})
    http.offline = True
    assert http.get_json("https://api.example/x", {"apiKey": "new"}) == 1  # a rotated key reuses the cache


def test_offline_mode_never_calls_the_network(tmp_path):
    http = CachedHttp(tmp_path, offline=True,
                      client=httpx.Client(transport=httpx.MockTransport(lambda r: pytest.fail("network!"))))
    with pytest.raises(OfflineMiss):
        http.get_json("https://api.example/x")


def test_http_errors_are_not_cached(tmp_path):
    http = CachedHttp(tmp_path, min_interval=0,
                      client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(429))))
    with pytest.raises(httpx.HTTPStatusError):
        http.get_json("https://api.example/x")
    assert not list(tmp_path.iterdir())


# --- climate rules ---------------------------------------------------------------


def climate(tmax, tmin=15.0, rain=20.0):
    """12 months with the given values (scalars or 12-item lists)."""
    as_list = lambda v: v if isinstance(v, list) else [v] * 12
    return [MonthClimate(a, b, c) for a, b, c in zip(as_list(tmax), as_list(tmin), as_list(rain))]


def test_monthly_climate_averages_days_and_sums_rain_per_month():
    daily = {"daily": {
        "time": ["2015-01-01", "2015-01-02", "2016-01-01"],
        "temperature_2m_max": [20, 30, 25], "temperature_2m_min": [10, 12, 14],
        "precipitation_sum": [5, 5, 30],
    }}
    jan = rules.monthly_climate(_full_year(daily))[0]
    assert jan.tmax == 25.0 and jan.tmin == 12.0
    assert jan.rain_mm == 20.0  # Jan 2015 = 10 mm, Jan 2016 = 30 mm -> average 20


def _full_year(daily):
    """Pad with one dry 20-degree day in every other month so all 12 exist."""
    d = {k: list(v) for k, v in daily["daily"].items()}
    for m in range(2, 13):
        d["time"].append(f"2015-{m:02d}-01")
        d["temperature_2m_max"].append(20)
        d["temperature_2m_min"].append(10)
        d["precipitation_sum"].append(0)
    return {"daily": d}


def test_best_months_excludes_hot_and_monsoon_months():
    temps = [25, 27, 31, 35, 37, 33, 30, 30, 31, 32, 29, 26]
    rain = [0, 0, 5, 20, 60, 500, 800, 600, 300, 100, 30, 5]
    assert rules.best_months(climate(temps, rain=rain)) == [1, 2, 3, 10, 11, 12]


def test_best_months_falls_back_to_three_least_bad():
    months = rules.best_months(climate([40] * 11 + [36]))  # always too hot
    assert len(months) == 3 and 12 in months


def test_avoid_tags_from_climate_crowds_and_distance():
    hot_wet_cold = climate([20] * 11 + [38], tmin=[2] + [15] * 11, rain=[10] * 11 + [700])
    assert rules.avoid_tags(hot_wet_cold, crowd=4, airport_road_km=150) == \
        ["crowds", "long drives", "heat", "cold", "rain"]
    assert rules.avoid_tags(climate(28), crowd=2, airport_road_km=30) == []


# --- getting there ---------------------------------------------------------------

AIRPORTS = [Airport("AAA", "Near", 10.0, 76.0), Airport("BBB", "Far", 12.0, 78.0)]
STATIONS = [Station("HALT", "Tiny halt", 10.01, 76.01, 2),
            Station("JN", "Junction", 10.3, 76.2, 80),
            Station("FAR", "Too far", 12.0, 78.0, 300)]


def test_nearest_airport_and_road_distance():
    airport, road_km = rules.nearest_airport(10.1, 76.1, AIRPORTS)
    assert airport.iata == "AAA" and 15 < road_km < 30  # ~15.6 km straight x 1.3


def test_best_station_skips_a_halt_with_too_few_trains():
    assert rules.best_station(10.0, 76.0, STATIONS).code == "JN"


def test_no_station_when_none_is_practical():
    assert rules.best_station(20.0, 70.0, STATIONS) is None


# --- crowd and tag rules ---------------------------------------------------------


def test_crowd_levels_are_quintiles():
    levels = rules.crowd_levels({f"p{i}": i * 100 for i in range(10)})
    assert levels["p0"] == 1 and levels["p9"] == 5
    assert sorted(set(levels.values())) == [1, 2, 3, 4, 5]


COUNTS = {"beach": 0, "forest": 0, "parks": 0, "peaks": 0, "heritage": 0,
          "worship": 0, "food": 0, "nightlife": 0, "spa": 0}


def counts(**kw):
    return {**COUNTS, **kw}


def test_settings_rules():
    wet = climate(28, rain=100)  # 1,200 mm a year: not a desert
    assert rules.settings(counts(beach=3), 10, wet) == ["beach"]
    assert rules.settings(counts(), 1500, wet) == ["hills"]
    assert rules.settings(counts(peaks=6), 700, wet) == ["hills"]   # foothills with peaks
    assert rules.settings(counts(peaks=1), 700, wet) == []          # just a plateau town
    assert rules.settings(counts(parks=2), 100, wet) == ["forest"]
    assert rules.settings(counts(), 200, climate(30, rain=20)) == ["desert"]
    assert rules.settings(counts(heritage=4, food=150), 300, wet) == ["heritage", "city"]
    # A busy town that fills an old 100-result page is not a city.
    assert rules.settings(counts(food=125, worship=100), 300, wet) == []


def test_interest_rules():
    found = rules.interests(counts(food=40, worship=25, nightlife=10, parks=1, spa=4),
                            ["beach", "heritage"])
    assert found == ["food", "temples", "history", "nightlife", "wildlife",
                     "water sports", "photography", "wellness"]
    assert "trekking" in rules.interests(counts(), ["hills"])
    assert "history" not in rules.interests(counts(heritage=50), ["beach"])  # follows the setting


def test_mood_rules_and_fallback():
    assert rules.moods(counts(), ["beach"], crowd=2) == ["calm", "romantic"]  # a beach alone isn't an adventure
    assert rules.moods(counts(peaks=12), ["hills"], crowd=4) == ["adventurous", "romantic"]
    assert "adventurous" in rules.moods(counts(), ["hills"], 3, elevation_m=3400)
    assert "adventurous" in rules.moods(counts(), ["forest"], 3, "Kaziranga National Park is a protected area")
    assert rules.moods(counts(nightlife=20, worship=100), ["city"], crowd=5) == ["social"]
    assert rules.moods(counts(nightlife=9), ["backwaters"], crowd=1) == ["calm", "romantic"]  # resort bars
    assert rules.moods(counts(), [], crowd=5) == ["calm"]  # never empty


# --- the whole build, on a fake fetcher --------------------------------------------

WEATHER = {"elevation": 1600.0, "daily": {
    "time": [f"2015-{m:02d}-15" for m in range(1, 13)],
    "temperature_2m_max": [22] * 12, "temperature_2m_min": [10] * 12,
    "precipitation_sum": [40] * 5 + [400] * 3 + [40] * 4,
}}


class FakeFetcher:
    def __init__(self):
        self.places = {"Hill Town": WikiPlace("Hill_Town", 10.1, 76.1, "a hill station"),
                       "Lake Town": WikiPlace("Lake_Town", 10.2, 76.2, "a lake town")}

    def wiki(self, title): return self.places[title]
    def views(self, title): return {"Hill_Town": 9000, "Lake_Town": 100}[title]
    def weather(self, lat, lon): return WEATHER
    def counts(self, lat, lon): return counts(food=50, peaks=4, spa=1)
    def airports(self): return AIRPORTS
    def stations(self): return STATIONS
    def road_km(self, start, end): return route_km(*start, *end)  # the old 1.3 x straight-line estimate


SEEDS = [{"id": "hill-town", "name": "Hill Town", "state": "Kerala", "wikipedia": "Hill Town"},
         {"id": "lake-town", "name": "Lake Town", "state": "Kerala", "wikipedia": "Lake Town"}]
PRICES = {s["id"]: {"hotel_budget_inr": "1000", "hotel_mid_inr": "3000", "hotel_upscale_inr": "9000",
                    "daily_spend_inr": "900"} for s in SEEDS}


def test_build_produces_valid_rows_with_evidence():
    dests, evidence = build.build(SEEDS, PRICES, {}, FakeFetcher(), date(2026, 10, 12))

    hill = dests[0]
    assert isinstance(hill, Destination)
    assert hill.settings == ["hills"] and "trekking" in hill.interests
    assert hill.best_months == [1, 2, 3, 4, 5, 9, 10, 11, 12]  # June to August is monsoon
    assert hill.airport_iata == "AAA" and hill.station_code == "JN"
    assert hill.crowd_level > dests[1].crowd_level  # more page views, more crowded
    assert hill.updated_on == date(2026, 10, 12)
    assert evidence["hill-town"].counts["food"] == 50


def test_early_override_feeds_the_later_rules():
    overrides = {"lake-town": [build.Override("settings+", "backwaters", "test")]}
    dests, _ = build.build(SEEDS, PRICES, overrides, FakeFetcher(), date(2026, 10, 12))
    lake = dests[1]
    assert "backwaters" in lake.settings
    assert "romantic" in lake.moods  # derived from the overridden setting


def test_late_overrides_replace_add_and_remove():
    overrides = {"hill-town": [build.Override("road_access", "false", "island"),
                               build.Override("station_code", "", "no trains"),
                               build.Override("interests-", "trekking", "test"),
                               build.Override("tags_avoid+", "rain", "test")]}
    hill = build.build(SEEDS, PRICES, overrides, FakeFetcher(), date(2026, 10, 12))[0][0]
    assert hill.road_access is False and hill.station_code is None
    assert "trekking" not in hill.interests and "rain" in hill.tags_avoid


def test_airport_override_measures_the_drive_from_the_chosen_airport():
    overrides = {"hill-town": [build.Override("airport_iata", "BBB", "more flights")]}
    hill = build.build(SEEDS, PRICES, overrides, FakeFetcher(), date(2026, 10, 12))[0][0]
    assert hill.airport_iata == "BBB"
    assert "long drives" in hill.tags_avoid  # BBB is ~360 km away by road


def test_invalid_rows_are_reported_together():
    class NoInterests(FakeFetcher):
        def counts(self, lat, lon): return counts()  # nothing nearby at all
        def weather(self, lat, lon): return {**WEATHER, "elevation": 100.0}

    # Every bad row is listed in one error, so one run shows all the fixes needed.
    with pytest.raises(ValueError) as error:
        build.build(SEEDS, PRICES, {}, NoInterests(), date(2026, 10, 12))
    assert "Some rows are invalid" in str(error.value)
    assert "hill-town:" in str(error.value) and "lake-town:" in str(error.value)


def test_missing_prices_and_bad_overrides_fail_early(tmp_path):
    with pytest.raises(ValueError, match="no row for"):
        build.build(SEEDS, {}, {}, FakeFetcher(), date(2026, 10, 12))
    path = tmp_path / "o.csv"
    path.write_text("id,column,value,reason\nnowhere,settings,beach,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unknown id"):
        build.read_overrides(path, {"hill-town"})
    path.write_text("id,column,value,reason\nhill-town,settings,beach,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="needs a reason"):
        build.read_overrides(path, {"hill-town"})


def test_csv_round_trip_and_change_report(tmp_path):
    dests, evidence = build.build(SEEDS, PRICES, {}, FakeFetcher(), date(2026, 10, 12))
    out = tmp_path / "d.csv"
    build.write_csv(dests, out)
    rows = build.read_csv(out)
    assert [Destination.model_validate(r) for r in rows] == dests  # the app can read what we write

    rows[0]["crowd_level"] = "1"
    diffs = build.changes(rows, dests)
    assert diffs == {"hill-town": [f"crowd_level: 1 -> {dests[0].crowd_level}"]}
    text = build.report(dests, evidence, diffs, date(2026, 10, 12))
    assert "Hill Town" in text and "crowd_level: 1 ->" in text


def test_real_input_files_are_consistent():
    """The checked-in seeds, prices and overrides agree with each other."""
    seeds = build.read_csv(build.SOURCES_DIR / "seeds.csv")
    ids = [s["id"] for s in seeds]
    prices = {r["id"] for r in build.read_csv(build.SOURCES_DIR / "price_estimates.csv")}
    assert len(ids) == len(set(ids))
    assert set(ids) == prices
    build.read_overrides(build.SOURCES_DIR / "overrides.csv", set(ids))  # raises if inconsistent


def test_best_station_takes_the_town_station_over_a_busier_junction():
    line = [Station("VAK", "Varkala", 8.73, 76.72, 48),      # ~3 km
            Station("QLN", "Kollam Jn", 8.89, 76.60, 130)]   # ~19 km, far busier
    assert rules.best_station(8.743, 76.697, line).code == "VAK"


def test_stopping_trains_ignores_trains_that_pass_through():
    schedule = [
        {"station_code": "RNI", "train_number": "1", "arrival": "10:00:00", "departure": "10:00:00"},
        {"station_code": "RNI", "train_number": "2", "arrival": "11:00:00", "departure": "11:02:00"},
        {"station_code": "SML", "train_number": "3", "arrival": "16:00:00", "departure": "None"},
    ]
    assert sources.stopping_trains(schedule) == {"RNI": {"2"}, "SML": {"3"}}


def test_spiritual_from_wikipedia_text_only():
    assert rules.is_spiritual("Gokarna is a historical temple town in Karnataka")
    assert rules.is_spiritual("one of the holiest sites in Sikhism")
    assert rules.is_spiritual("known for its ashrams and yoga")
    assert not rules.is_spiritual("a beach resort with many churches")
    assert "spiritual" in rules.moods(counts(), [], 3, "a major pilgrimage centre")
    assert "spiritual" not in rules.moods(counts(worship=100), ["city"], 5, "a city")  # count no longer counts


def test_best_months_include_a_crisp_hill_winter():
    # Highs of 13 deg C and little rain: the season in a hill town, not too cold.
    assert 12 in rules.best_months(climate([20] * 11 + [13]))
    assert 12 not in rules.best_months(climate([20] * 11 + [10]))


class _FakePlacesHttp:
    def get_json(self, url, params):
        named = {"properties": {"name": "Old Fort"}}
        unnamed = {"properties": {}}
        return {"features": [named, unnamed, unnamed]}


def test_place_counts_count_only_named_heritage():
    found = sources.place_counts(_FakePlacesHttp(), "key", 12.3, 76.6)
    assert found["heritage"] == 1   # unnamed historic buildings don't count
    assert found["food"] == 3       # every other group counts everything


# --- road distances (the last leg) -------------------------------------------------

def test_build_stores_the_road_distance_from_the_airport_and_station():
    hill = build.build(SEEDS, PRICES, {}, FakeFetcher(), date(2026, 10, 12))[0][0]
    airport = next(a for a in AIRPORTS if a.iata == hill.airport_iata)
    station = next(s for s in STATIONS if s.code == hill.station_code)
    assert hill.airport_road_km == round(route_km(airport.lat, airport.lon, hill.lat, hill.lon))
    assert hill.station_road_km == round(route_km(station.lat, station.lon, hill.lat, hill.lon))


def test_no_station_means_no_station_distance():
    overrides = {"hill-town": [build.Override("station_code", "", "no trains")]}
    hill = build.build(SEEDS, PRICES, overrides, FakeFetcher(), date(2026, 10, 12))[0][0]
    assert hill.station_code is None and hill.station_road_km is None


def test_station_override_measures_from_that_station():
    other = next(s for s in STATIONS if s.code != "JN")
    overrides = {"hill-town": [build.Override("station_code", other.code, "the practical station")]}
    hill = build.build(SEEDS, PRICES, overrides, FakeFetcher(), date(2026, 10, 12))[0][0]
    assert hill.station_road_km == round(route_km(other.lat, other.lon, hill.lat, hill.lon))


def test_unroutable_airport_needs_an_override():
    class Island(FakeFetcher):
        def road_km(self, start, end): return None

    with pytest.raises(ValueError, match="airport_road_km override"):
        build.build(SEEDS, PRICES, {}, Island(), date(2026, 10, 12))
    ferry = {sid: [build.Override("airport_road_km", "70", "ferry"),
                   build.Override("station_code", "", "island")] for sid in ("hill-town", "lake-town")}
    hill = build.build(SEEDS, PRICES, ferry, Island(), date(2026, 10, 12))[0][0]
    assert hill.airport_road_km == 70


class _FakeRoutingHttp:
    """Routing fails from a point off the road network until it is snapped to a street."""

    def __init__(self):
        self.calls = []

    def get_json(self, url, params):
        self.calls.append(url)
        if url == sources.GEOAPIFY_REVERSE:
            return {"results": [{"lat": float(params["lat"]) + 0.01, "lon": float(params["lon"])}]}
        if params["waypoints"].startswith("26.681,"):     # the runway point
            request = httpx.Request("GET", url)
            raise httpx.HTTPStatusError("400", request=request, response=httpx.Response(400, request=request))
        return {"features": [{"properties": {"distance": 73000}}]}


def test_road_km_snaps_to_the_nearest_street_when_a_point_is_off_road():
    http = _FakeRoutingHttp()
    assert sources.road_km(http, "key", (26.681, 88.329), (27.038, 88.263)) == 73.0
    assert http.calls.count(sources.GEOAPIFY_REVERSE) == 2   # both ends snapped, then routed again


def test_road_km_is_none_when_even_the_street_is_unroutable():
    class NoRoad(_FakeRoutingHttp):
        def get_json(self, url, params):
            if url == sources.GEOAPIFY_ROUTING:
                request = httpx.Request("GET", url)
                raise httpx.HTTPStatusError("400", request=request, response=httpx.Response(400, request=request))
            return super().get_json(url, params)

    assert sources.road_km(NoRoad(), "key", (11.6, 92.7), (11.96, 93.0)) is None


def test_station_and_its_distance_go_together():
    with pytest.raises(ValueError, match="station_road_km"):
        Destination.model_validate({**build.to_csv_row(build.build(SEEDS, PRICES, {}, FakeFetcher(),
                                                                   date(2026, 10, 12))[0][0]),
                                    "station_road_km": ""})
