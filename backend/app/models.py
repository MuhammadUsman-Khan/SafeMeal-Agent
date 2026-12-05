"""SQLite tables (master spec §4).

Privacy rule: these tables hold allergen knowledge and anonymous aggregates only.
Never store photos, user-typed text, IPs or anything that identifies a person.
"""

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class Allergen(SQLModel, table=True):
    key: str = Field(primary_key=True)
    label: str
    icon: str
    sort_order: int = 0


class AllergenTerm(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    allergen_key: str = Field(foreign_key="allergen.key", index=True)
    term: str
    severity: str  # "avoid" | "careful"
    note: str = ""


class CheckLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    allergen_keys: str = ""  # comma-separated keys only
    item_count: int = 0
    avoid_count: int = 0
    careful_count: int = 0
    safe_count: int = 0
    safety_net_overrides: int = 0
    used_photo: bool = False
    latency_ms: int = 0


class CachedResult(SQLModel, table=True):
    key: str = Field(primary_key=True)
    payload_json: str
