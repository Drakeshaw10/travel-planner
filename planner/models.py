"""Typed shapes for what the agents pull out of the conversation.

The profiler and constraints nodes ask the LLM to fill these models from chat.
LLM output is untrusted text, so every field here is checked by Pydantic before
the rest of the app uses it: wrong types, numbers out of range and unknown tags
never reach the scorer or the pricing code.

In graph state these models are stored as plain dicts
(`model.model_dump(mode="json")`) and rebuilt with `Model.model_validate(d)`.
See planner/graph/state.py for why.
"""

from datetime import date, datetime
from typing import ClassVar, Literal, Self, get_args

from pydantic import BaseModel, Field, ValidationInfo, field_validator, model_validator

# --- Fixed tag vocabulary ----------------------------------------------------
# The profiler may only use these tags, and destinations.csv will tag places
# with the same words, so a preference can always be matched to a destination.
# Each vocabulary is written once, as a Literal type (so Pydantic and the JSON
# schema sent to the LLM both know the allowed values), and the tuple of values
# is derived from it with get_args() for prompts and lookups.
Setting = Literal["beach", "hills", "forest", "desert", "backwaters", "heritage", "city"]
Mood = Literal["calm", "adventurous", "romantic", "social", "spiritual"]
Interest = Literal[
    "food", "trekking", "wildlife", "temples", "history",
    "nightlife", "water sports", "photography", "wellness",
]
Avoid = Literal["crowds", "long drives", "heat", "cold", "rain"]
Pace = Literal["slow", "balanced", "packed"]
Mode = Literal["flight", "train", "bus"]

SETTINGS: tuple[str, ...] = get_args(Setting)
MOODS: tuple[str, ...] = get_args(Mood)
INTERESTS: tuple[str, ...] = get_args(Interest)
AVOIDS: tuple[str, ...] = get_args(Avoid)
MODES: tuple[str, ...] = get_args(Mode)


class Extracted(BaseModel):
    """Shared behaviour for models the LLM fills in a little at a time."""

    # Which vocabulary each tag-list field uses. Subclasses fill this in.
    # ClassVar tells Pydantic this is a class-level constant, not a field.
    VOCAB: ClassVar[dict[str, tuple[str, ...]]] = {}

    @field_validator("*", mode="before")
    @classmethod
    def _keep_known_tags(cls, value, info: ValidationInfo):
        """Clean tag lists *before* type checking: lower-case, trim, de-duplicate,
        and drop any tag that isn't in the vocabulary.

        Why drop instead of reject: with a strict Literal, one invented tag
        ("seaside" instead of "beach") would fail the whole LLM answer and lose
        every good value in it. Dropping keeps the good values; the profiler
        simply asks again about whatever is still missing.
        """
        allowed = cls.VOCAB.get(info.field_name)
        if allowed is None:
            return value  # not a tag-list field: leave it to normal validation
        if value is None:
            return []
        if isinstance(value, str):
            value = [value]  # LLMs sometimes send one tag instead of a list
        cleaned: list[str] = []
        for item in value:
            tag = item.strip().lower() if isinstance(item, str) else None
            if tag in allowed and tag not in cleaned:
                cleaned.append(tag)
        return cleaned

    def merged(self, new: Self) -> Self:
        """Return a copy of self updated with every value `new` actually provides.

        Rule: a field in `new` replaces the old value only if it says something,
        i.e. it is not None and not an empty list. So an LLM answer that
        only mentions the budget can't wipe out the dates found earlier.

        Lists are *replaced*, not added to. The extracting node shows the LLM
        the current values and asks for the full updated list, which is what
        lets a user take something back ("actually, no beaches").
        """
        updates = {name: value for name, value in new if value not in (None, [])}
        return self.model_copy(update=updates)


class Preferences(Extracted):
    """What kind of trip the user wants. Filled by the profiler node."""

    VOCAB = {"settings": SETTINGS, "moods": MOODS, "interests": INTERESTS, "avoid": AVOIDS}

    settings: list[Setting] = []
    moods: list[Mood] = []
    interests: list[Interest] = []
    avoid: list[Avoid] = []
    pace: Pace | None = None

    def is_complete(self) -> bool:
        """Enough to score destinations. `avoid` is optional: many people avoid nothing."""
        return bool(self.settings and self.moods and self.interests and self.pace)


class TripInputs(Extracted):
    """The practical facts of the trip. Filled by the constraints node.

    Every field starts as None, meaning "not asked or not answered yet", which
    is different from an answer such as 0 children. `missing()` relies on that.
    The limits (`ge`/`le`) are enforced here rather than trusted to the prompt,
    because the LLM can't be relied on to respect them.
    """

    VOCAB = {"modes": MODES}

    origin_city: str | None = None
    start_date: date | None = None
    nights: int | None = Field(None, ge=1, le=14)
    adults: int | None = Field(None, ge=1, le=6)
    # LLD.md has `children: int = 0`. It is None here instead, so that "not said
    # yet" is different from "no children": with a 0 default, merged() could
    # never tell an answer of 0 from a field the LLM left blank.
    children: int | None = Field(None, ge=0, le=4)
    budget_inr: int | None = Field(None, gt=0)  # total for the whole group
    modes: list[Mode] = []

    # Past start dates are not rejected here: "today" changes, which makes such
    # a validator hard to test. The constraints node checks that, because it
    # already puts today's date in its prompt.

    def missing(self) -> list[str]:
        """Fields still needed before destinations can be priced, in asking order.

        `children` is not listed: if nobody mentions children, assume none.
        """
        return [f for f in ("origin_city", "start_date", "nights", "adults",
                            "budget_inr", "modes") if not getattr(self, f)]

    @property
    def travellers(self) -> int:
        """Everyone travelling, for per-person costs. Unknown children count as 0."""
        return (self.adults or 0) + (self.children or 0)


# --- Reference data rows (planner/data/*.csv) ----------------------------------
# Unlike Preferences/TripInputs, these are *strict*: the data is written by hand,
# so an unknown tag or a bad number is a typo to fix, not LLM noise to drop.
# Validation errors name the field, and tests/test_reference_data.py checks
# every row.

def _split_list(value):
    """CSV cells hold lists as "a|b|c"; an empty cell is an empty list."""
    if isinstance(value, str):
        return [part.strip() for part in value.split("|") if part.strip()]
    return value


class Destination(BaseModel):
    """One row of destinations.csv (see planner/data/README.md for each column)."""

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    name: str = Field(min_length=1)
    state: str = Field(min_length=1)
    lat: float = Field(ge=6, le=37)    # India's bounding box, to catch swapped lat/lon
    lon: float = Field(ge=68, le=98)
    settings: list[Setting] = Field(min_length=1)
    moods: list[Mood] = Field(min_length=1)
    interests: list[Interest] = Field(min_length=1)
    tags_avoid: list[Avoid] = []
    best_months: list[int] = Field(min_length=1)
    crowd_level: int = Field(ge=1, le=5)
    airport_iata: str = Field(pattern=r"^[A-Z]{3}$")
    station_code: str | None = Field(None, pattern=r"^[A-Z]{2,5}$")
    road_access: bool
    # The last leg, by road, from the airport and from the station (Geoapify
    # Routing at build time). Not in LLD.md's schema: pricing charges for it
    # and treats an arrival point over 200 km away as impractical.
    airport_road_km: int = Field(ge=0)
    station_road_km: int | None = Field(None, ge=0)
    hotel_budget_inr: int = Field(gt=0)
    hotel_mid_inr: int = Field(gt=0)
    hotel_upscale_inr: int = Field(gt=0)
    daily_spend_inr: int = Field(gt=0)
    updated_on: date

    @field_validator("settings", "moods", "interests", "tags_avoid", "best_months", mode="before")
    @classmethod
    def _lists(cls, value):
        return _split_list(value)

    @field_validator("station_code", "station_road_km", mode="before")
    @classmethod
    def _blank_is_none(cls, value):
        # 0 km is a real distance (the station is in town): only blanks are None.
        return None if value in ("", None) else value

    @field_validator("best_months")
    @classmethod
    def _months(cls, value: list[int]) -> list[int]:
        if any(m < 1 or m > 12 for m in value) or len(set(value)) != len(value):
            raise ValueError("best_months must be distinct months from 1 to 12")
        return value

    @model_validator(mode="after")
    def _station_has_a_distance(self) -> Self:
        if (self.station_code is None) != (self.station_road_km is None):
            raise ValueError("station_code and station_road_km go together: both set or both blank")
        return self

    @model_validator(mode="after")
    def _bands_in_order(self) -> Self:
        if not self.hotel_budget_inr < self.hotel_mid_inr < self.hotel_upscale_inr:
            raise ValueError("hotel bands must rise: budget < mid < upscale")
        return self


class Origin(BaseModel):
    """One row of origins.csv: a city users travel from."""

    city: str = Field(min_length=1)
    state: str = Field(min_length=1)
    lat: float = Field(ge=6, le=37)
    lon: float = Field(ge=68, le=98)
    airport_iata: str = Field(pattern=r"^[A-Z]{3}$")
    station_code: str = Field(pattern=r"^[A-Z]{2,5}$")
    aliases: list[str] = []

    @field_validator("aliases", mode="before")
    @classmethod
    def _lists(cls, value):
        return [a.lower() for a in _split_list(value)]


class Reason(BaseModel):
    """One line on why a shortlisted place suits this user. Written by the LLM."""

    dest_id: str
    reason: str


class ShortlistReasons(BaseModel):
    """What the shortlist node asks the LLM for: one reason per candidate, in one call.

    Like Preferences and TripInputs this is untrusted LLM output. The node keeps
    only reasons whose dest_id is on the shortlist, trims long ones, and writes
    its own for any the model left out (planner/graph/nodes/shortlist.py).
    """

    reasons: list[Reason] = []


class Candidate(BaseModel):
    """One destination on the shortlist (LLD.md "State").

    planner.scoring.rank() fills the id, name and score; the feasibility node
    fills the two prices and the shortlist node the reason.
    """

    dest_id: str
    name: str
    score: float
    floor_inr: int = 0      # cheapest plausible total for the group
    typical_inr: int = 0    # the same with the mid hotel band
    reason: str = ""        # one line, written by the shortlist node


class PricedItem(BaseModel):
    """One priced line of a trip (LLD.md "State"): a fare, a night's stay, a day's food.

    Every price carries where it came from and whether it is an estimate, so the
    itinerary can be honest about each number (HLD.md "Price honesty").
    """

    kind: Literal["transport", "hotel", "activity", "food", "local"]
    label: str
    day: int | None = None        # 1 = first day; None = whole trip
    amount_inr: int
    source: str                   # "serpapi", "fare_chart", "entry_fees", "estimate"
    fetched_at: datetime | None = None
    is_estimate: bool
    url: str | None = None
