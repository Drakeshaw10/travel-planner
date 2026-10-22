"""The scorer node: ranks every destination against the user's preferences.

No LLM and no API call: planner/scoring.py is a fixed formula, so the same
answers always give the same candidates. Runs once the trip is fully
described (phase "selection"), right after the constraints node.
"""

from collections.abc import Callable, Sequence

from planner.models import Destination, Preferences, TripInputs
from planner.scoring import rank

# LLD.md: the scorer keeps 10 (more when places tie with the 10th), and
# feasibility cuts those to the 5 that fit the budget. Scoring more than will
# be shown leaves room for the ones that are too expensive or can't be reached.
CANDIDATES = 10


def make_scorer(destinations: Callable[[], Sequence[Destination]]):
    """Build the scorer around a function that returns the destination rows.

    Passed in rather than imported: the app reads them from Neon
    (planner/db.py), tests from the CSV (planner.reference).
    """

    def scorer(state) -> dict:
        prefs = Preferences.model_validate(state.get("preferences", {}))
        trip = TripInputs.model_validate(state["trip"])
        # Season fit is judged on the month the trip starts.
        rows = list(destinations())
        ranked = rank(prefs, trip.start_date.month, rows, k=len(rows))
        # Keep everything tied with the last one kept too. Ties are common
        # (many places score 0.95), and feasibility breaks them by price; a
        # cut here would drop tied places alphabetically before they're priced.
        kept = [c for c in ranked if ranked and c.score >= ranked[min(CANDIDATES, len(ranked)) - 1].score]
        return {"candidates": [c.model_dump() for c in kept]}

    return scorer
