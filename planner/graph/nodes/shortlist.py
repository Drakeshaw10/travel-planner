"""The shortlist node: one line per candidate on why it suits this user.

Runs after feasibility has kept the places that fit the budget. One structured
LLM call writes every reason at once (LLD.md: "one structured call for all
reasons"), so a shortlist costs one call however many places are on it.

The model only writes words. Which places are on the list, their order and
their prices all come from scoring.py and pricing.py, and the prompt tells the
model not to mention prices, so nothing it invents can change a number.
"""

import json
import logging
from collections.abc import Callable, Sequence

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from planner.graph.nodes.extraction import extract
from planner.models import Destination, Preferences, ShortlistReasons

logger = logging.getLogger(__name__)

# A card has room for one sentence. A longer answer is cut at a word boundary
# rather than rejected: the rest of the reasons are still good.
MAX_REASON_CHARS = 180

SYSTEM_PROMPT = """\
You write the one-line reasons on a travel shortlist for someone in India.

What they want: {preferences}

The shortlisted places, best match first, with the planner's tags for each:
{places}

For EVERY place, write one warm, specific sentence (at most 25 words) on why it
suits what they want. Tie it to their settings, moods and interests. You may use
well-known facts about the place. Never mention prices, costs, hotels or dates:
the planner shows its own price estimates next to your sentence.

Return one reason per place, using the place's id exactly as given.
"""


def build_prompt(prefs: Preferences, places: list[Destination]) -> str:
    """The instructions, with the user's preferences and each place's tags."""
    rows = [{"id": d.id, "name": d.name, "state": d.state, "settings": d.settings,
             "moods": d.moods, "interests": d.interests} for d in places]
    return SYSTEM_PROMPT.format(
        preferences=json.dumps(prefs.model_dump(mode="json", exclude_none=True, exclude_defaults=True)),
        places=json.dumps(rows, indent=2),
    )


def fallback_reason(prefs: Preferences, d: Destination) -> str:
    """A plain reason from the matching tags, for a place the model left out."""
    matched = [t for t in (*prefs.settings, *prefs.moods, *prefs.interests)
               if t in (*d.settings, *d.moods, *d.interests)]
    if matched:
        return f"A good match for {', '.join(matched[:3])}."
    return "A good fit for when you're travelling."


def trim(text: str, limit: int = MAX_REASON_CHARS) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def make_shortlist(llm: BaseChatModel, destinations: Callable[[], Sequence[Destination]]):
    """Build the shortlist node around a model and the destination rows (see make_scorer)."""
    # json_schema and include_raw, as in the profiler and constraints nodes,
    # so extract() can retry once on a bad answer.
    writer = llm.with_structured_output(ShortlistReasons, method="json_schema", include_raw=True)

    def shortlist(state) -> dict:
        prefs = Preferences.model_validate(state.get("preferences", {}))
        candidates = state.get("candidates", [])
        by_id = {d.id: d for d in destinations()}
        places = [by_id[c["dest_id"]] for c in candidates]

        messages = [SystemMessage(build_prompt(prefs, places)),
                    HumanMessage("Write the reasons for my shortlist.")]
        found = extract(writer, messages, "shortlist")
        written = {r.dest_id: r.reason for r in (found.reasons if found else []) if r.reason.strip()}
        if missing := [c["dest_id"] for c in candidates if c["dest_id"] not in written]:
            logger.info("shortlist: no reason from the model for %s; using fallbacks", missing)

        updated = [{**c, "reason": trim(written.get(c["dest_id"]) or fallback_reason(prefs, by_id[c["dest_id"]]))}
                   for c in candidates]
        # A new shortlist replaces any earlier pick: after "Change trip
        # details" the old choice may no longer be on the list.
        return {"candidates": updated, "selected": None}

    return shortlist
