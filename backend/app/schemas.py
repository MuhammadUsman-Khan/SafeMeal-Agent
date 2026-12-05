"""API request/response models — the frozen contract (master spec §5).

Owned by A1. A2 (gemini.py, safety_net.py) and B (frontend/src/types.ts) depend on
these shapes. Do not rename or remove fields without agreeing with the whole team.
"""

from typing import Literal

from pydantic import BaseModel, Field

Rating = Literal["avoid", "careful", "safe"]
Severity = Literal["avoid", "careful"]
Source = Literal["typed", "photo"]

DEFAULT_GENERAL_NOTE = (
    "Always check the package label for allergen and cross-contamination warnings. "
    "SafeMeal gives guidance, not medical advice."
)


class Item(BaseModel):
    name: str
    rating: Rating
    reason: str
    explanation: str = ""
    matched_allergens: list[str] = Field(default_factory=list)
    source: Source = "typed"
    safety_net_override: bool = False


class PhotoReadout(BaseModel):
    photo_index: int  # 1-based, in upload order
    readable: bool
    detected_text: str = ""


class Recipe(BaseModel):
    title: str
    uses: list[str]
    time_minutes: int
    steps: list[str]


class Summary(BaseModel):
    avoid: int = 0
    careful: int = 0
    safe: int = 0


class CheckResponse(BaseModel):
    summary: Summary = Field(default_factory=Summary)
    items: list[Item] = Field(default_factory=list)  # sorted avoid -> careful -> safe
    photo_readouts: list[PhotoReadout] = Field(default_factory=list)
    needs_typed_input: bool = False
    needs_typed_input_message: str | None = None
    recipes: list[Recipe] = Field(default_factory=list)
    general_note: str = DEFAULT_GENERAL_NOTE
    latency_ms: int = 0


class TermRule(BaseModel):
    """One allergen-knowledge rule, loaded from SQLite and passed to the safety net."""

    allergen_key: str
    term: str
    severity: Severity
    note: str


# ---- Other endpoints -------------------------------------------------------


class AllergenOut(BaseModel):
    key: str
    label: str
    icon: str
    sort_order: int


class TopAllergen(BaseModel):
    key: str
    label: str
    count: int


class StatsResponse(BaseModel):
    total_checks: int
    items_checked: int
    avoid_flagged: int
    safety_net_overrides: int
    top_allergens: list[TopAllergen]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model: str
    ai_mode: Literal["live", "stub"]


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
