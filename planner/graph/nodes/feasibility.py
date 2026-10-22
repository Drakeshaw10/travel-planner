"""The feasibility node: keeps the candidates the user can afford.

Prices each of the scorer's candidates with planner/pricing.py (tables only,
no API calls) and keeps up to SHORTLIST_SIZE whose cheapest plausible total
fits the budget, best score first and, among equal scores, cheapest first. Each kept candidate gets `floor_inr` (budget
hotel) and `typical_inr` (mid hotel), the range the shortlist shows.

If none fits, the trip goes back to the constraints phase with a `shortfall`
saying how close the cheapest one came, and the chat node asks the user what
to change. That keeps the user in the conversation instead of at a dead end.
"""

from collections.abc import Callable, Sequence

from planner.models import Candidate, Destination, Origin, TripInputs
from planner.pricing import estimate
from planner.reference import find_origin

SHORTLIST_SIZE = 5   # LLD.md "Limits"


def unknown_origin_problem(city: str, origins: Sequence[Origin]) -> str:
    """The message for a city we have no prices from. Also used by the constraints node."""
    names = ", ".join(sorted(o.city for o in origins))
    return (f"We can't price trips from {city} yet. The cities we cover are: {names}. "
            "Choose the nearest one.")


def make_feasibility(destinations: Callable[[], Sequence[Destination]],
                     origins: Callable[[], Sequence[Origin]]):
    """Build the node around functions that return the reference rows (see make_scorer)."""

    def feasibility(state) -> dict:
        trip = TripInputs.model_validate(state["trip"])
        known_origins = origins()
        origin = find_origin(trip.origin_city, known_origins)
        if origin is None:
            # The constraints node checks the city, so this only happens for
            # a trip saved before that check existed, or a city removed from
            # origins.csv since. Ask again rather than fail.
            return {
                "candidates": [],
                "phase": "constraints",
                "trip": trip.model_copy(update={"origin_city": None}).model_dump(mode="json"),
                "trip_problems": [unknown_origin_problem(trip.origin_city, known_origins)],
            }

        by_id = {d.id: d for d in destinations()}
        fits: list[dict] = []
        cheapest: tuple[str, int] | None = None   # (name, floor) over every reachable candidate
        for c in state.get("candidates", []):
            dest = by_id.get(c["dest_id"])
            floor = estimate(trip, origin, dest, "budget") if dest else None
            if floor is None:
                continue   # removed from the table since scoring, or unreachable by the chosen modes
            if cheapest is None or floor.total < cheapest[1]:
                cheapest = (dest.name, floor.total)
            if floor.total <= trip.budget_inr:
                typical = estimate(trip, origin, dest, "mid")
                fits.append(Candidate.model_validate(c).model_copy(
                    update={"floor_inr": floor.total, "typical_inr": typical.total}).model_dump())

        if fits:
            # Best score first; among equal scores the cheaper floor (the
            # user's choice, 2026-10-22). Without it ties fell to alphabetical
            # order. Note the floor is mostly hotel and daily spend: sleeper
            # fares are small, so a far place with cheap hotels can still win
            # a tie (Delhi hills: Lonavala, 1,163 km, is third). Id last, so
            # the order is fixed even when two floors are equal.
            fits.sort(key=lambda c: (-c["score"], c["floor_inr"], c["dest_id"]))
            return {"candidates": fits[:SHORTLIST_SIZE], "shortfall": None}
        return {
            "candidates": [],
            "phase": "constraints",
            "shortfall": {
                "budget_inr": trip.budget_inr,
                "cheapest_name": cheapest[0] if cheapest else None,
                "cheapest_floor_inr": cheapest[1] if cheapest else None,
            },
        }

    return feasibility
