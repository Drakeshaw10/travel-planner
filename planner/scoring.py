"""Rank destinations against the user's preferences (LLD.md "Discovery scoring").

    score = 0.35 S + 0.25 M + 0.20 I + 0.10 T + 0.10 C - 0.20 A

The LLM only turns chat into Preferences; the ranking is this fixed formula,
so the same answers always give the same shortlist and the numbers can be
unit-tested. No LLM, network or database here: the scorer node passes in the
destination rows.
"""

from planner.models import Candidate, Destination, Preferences

# The weights are LLD.md's starting point, to tune by hand. Kept as named
# constants so a test or a later tuning pass can see them in one place.
W_SETTING = 0.35
W_MOOD = 0.25
W_INTEREST = 0.20
W_SEASON = 0.10
W_CROWD = 0.10
W_AVOID = 0.20     # subtracted once per avoid tag the destination has

NEUTRAL = 0.5      # the user said nothing on this term: neither helps nor hurts any place

# destinations.csv tags "heat" and "rain" from the worst month of the year
# (scripts/destinations/rules.py: hottest month's high >= 37, wettest >= 600 mm).
# A best month is by definition neither (high <= 34, rain < 150 mm), so in a
# best month these two don't count as hits; otherwise Goa in December would be
# marked down for its July monsoon. Not in LLD.md, which counts every tag.
# "cold" still counts: a pleasant-by-day hill month can still have freezing nights.
SEASONAL_AVOIDS = {"heat", "rain"}


def match(wanted: list[str], has: list[str]) -> float:
    """Share of the wanted tags the destination has; NEUTRAL if nothing was wanted."""
    return len(set(wanted) & set(has)) / len(wanted) if wanted else NEUTRAL


def season_fit(month: int, best_months: list[int]) -> float:
    """1 in a best month, 0.5 a month either side (December and January are neighbours), else 0."""
    if month in best_months:
        return 1.0
    before, after = (month - 2) % 12 + 1, month % 12 + 1
    return 0.5 if before in best_months or after in best_months else 0.0


def crowd_fit(avoid: list[str], crowd_level: int) -> float:
    """1 for the quietest place down to 0 for the busiest, if the user avoids crowds."""
    return 1 - (crowd_level - 1) / 4 if "crowds" in avoid else NEUTRAL


def avoid_hits(avoid: list[str], d: Destination, month: int) -> int:
    hits = set(avoid) & set(d.tags_avoid)
    if month in d.best_months:
        hits -= SEASONAL_AVOIDS
    return len(hits)


def terms(prefs: Preferences, month: int, d: Destination) -> dict[str, float]:
    """Each term of the formula, 0 to 1 (A is a count). Kept separate for tests and debugging."""
    return {
        "S": match(prefs.settings, d.settings),
        "M": match(prefs.moods, d.moods),
        "I": match(prefs.interests, d.interests),
        "T": season_fit(month, d.best_months),
        "C": crowd_fit(prefs.avoid, d.crowd_level),
        "A": avoid_hits(prefs.avoid, d, month),
    }


def score_destination(prefs: Preferences, month: int, d: Destination) -> float:
    t = terms(prefs, month, d)
    return (W_SETTING * t["S"] + W_MOOD * t["M"] + W_INTEREST * t["I"]
            + W_SEASON * t["T"] + W_CROWD * t["C"] - W_AVOID * t["A"])


def rank(prefs: Preferences, month: int, rows: list[Destination], k: int = 10) -> list[Candidate]:
    """The k best destinations for `month` (1-12, the trip's start month), best first.

    Ties are broken by id, so the order never depends on the order of `rows`
    (a database query without `order by` can return them in any order).
    """
    scored = sorted(((score_destination(prefs, month, d), d) for d in rows),
                    key=lambda pair: (-pair[0], pair[1].id))
    return [Candidate(dest_id=d.id, name=d.name, score=round(s, 3)) for s, d in scored[:k]]
