# Reference data

Tables the planner uses to score destinations and estimate costs without any API calls. These CSVs in git are the source of truth: `scripts/load_destinations.py` copies `destinations.csv` and `origins.csv` into Neon, and the fare tables are read straight from here. `tests/test_reference_data.py` checks every row, so a typo fails the tests instead of the app.

**`destinations.csv` is generated: don't edit it by hand.** `scripts/build_destinations.py` builds it from free public sources (Wikipedia, Wikimedia page views, Open-Meteo, Geoapify Places, OurAirports, datameet railways), using written rules in `scripts/destinations/rules.py`. The hand-maintained inputs are in `sources/`:

| File | What you edit there |
| --- | --- |
| `sources/seeds.csv` | Which places are included, and each one's Wikipedia article |
| `sources/price_estimates.csv` | Hotel bands and daily spend. **Estimates** until a SerpApi hotel run replaces the bands |
| `sources/overrides.csv` | A deliberate exception to a rule for one place. Every override needs a reason. `column+` adds list items, `column-` removes them |
| `sources/build_report.md` | Generated: the evidence behind every row, for review |

To change a row: fix a rule (if it's wrong in general) or add an override (if one place is special), then rebuild. Raw API responses are cached in `sources/cache/` (gitignored), so rebuilding after the first run costs no API quota. Map-derived counts come from OpenStreetMap data (c) OpenStreetMap contributors, ODbL.

`origins.csv` and the fare tables are still hand-written. Every price in this folder is an **estimate** and is shown to users as one.

## Format rules

- Lists go in one cell, separated by `|`, e.g. `hills|forest`. Leave the cell empty for an empty list.
- Tags must come from the vocabulary in `planner/models.py` (`Setting`, `Mood`, `Interest`, `Avoid`), the same words the profiler uses, so a user's preferences can always match a destination.
- Money is whole rupees (INR). Distances are kilometres.

## `destinations.csv`

| Column | Meaning |
| --- | --- |
| `id` | Lower-case slug, unique, e.g. `north-goa` |
| `name`, `state` | As shown to users |
| `lat`, `lon` | Decimal degrees, roughly the town centre |
| `settings`, `moods`, `interests` | What the place offers (at least one each) |
| `tags_avoid` | Things the place is known for that some users avoid (`crowds`, `long drives`, `heat`, `cold`, `rain`) |
| `best_months` | Months (1–12) when it is at its best |
| `crowd_level` | 1 (quiet) to 5 (very crowded) |
| `airport_iata` | The practical nearest airport with regular flights (not always the closest one) |
| `station_code` | Nearest railway station with useful trains; empty if trains aren't a practical way in |
| `road_access` | `false` only when buses can't reach it at all (islands) |
| `airport_road_km` | Road distance from `airport_iata` to the place, km (Geoapify Routing). An override when no road reaches it (Havelock: the ferry) |
| `station_road_km` | Road distance from `station_code`, km; empty exactly when `station_code` is |
| `hotel_budget_inr`, `hotel_mid_inr`, `hotel_upscale_inr` | Typical price **per room per night**, peak season |
| `daily_spend_inr` | Food and local transport **per person per day** |
| `updated_on` | Date the row's numbers were last checked |

`road_access`, `airport_road_km` and `station_road_km` are not in LLD.md's original schema. Without `road_access`, the price estimate would offer a bus fare to the Andaman Islands; the two distances price the last leg and rule out an airport or station more than 200 km away (planner/pricing.py).

## `origins.csv`

Cities users travel from, with their main airport and station. `aliases` (not in LLD.md) lists other names people type ("Bangalore", "Bombay", "Gurgaon") so the user's origin can be matched to a row.

## Fare tables (estimates)

| File | Contents | Basis |
| --- | --- | --- |
| `train_fares.csv` | Per-km fare and minimum fare by class (`sleeper`, `3a`, `2a`) | Rough averages of Indian Railways base fares; reservation charges and GST folded in |
| `bus_fares.csv` | Per-km fare by type (`ordinary`, `ac_sleeper`) | Rough averages of state and private operators |
| `flight_bands.csv` | One-way economy fare per person by distance band (`max_km` is the band's upper limit) | Typical advance-booking fares; real prices vary a lot by date |

Live flight and hotel prices come later from SerpApi. These tables are the fallback and the basis of the cost floor.
