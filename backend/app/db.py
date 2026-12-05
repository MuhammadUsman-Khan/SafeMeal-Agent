import importlib
import json
import logging
from collections.abc import Iterator
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine, delete

from app.config import get_settings
from app.models import Allergen, AllergenTerm, CachedResult
from app.schemas import CheckResponse

log = logging.getLogger("safemeal.db")

DEMO_KEY = "demo_amna"

_settings = get_settings()
Path(_settings.db_path).parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(
    f"sqlite:///{_settings.db_path}",
    connect_args={"check_same_thread": False},
)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def _load_seed_module():
    """Prefer A2's real knowledge base; fall back to A1's placeholder."""
    try:
        module = importlib.import_module("app.seed_data")  # owned by A2
        log.info("Seeding from app.seed_data")
        return module
    except ModuleNotFoundError as e:
        if e.name != "app.seed_data":
            raise  # a real import error inside A2's module: surface it
        log.warning("app.seed_data not found, seeding from placeholder")
        return importlib.import_module("app.seed_placeholder")


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    seed()


def seed() -> None:
    """Idempotent: knowledge tables are rebuilt from code on every start.

    CheckLog (anonymous stats) is never touched here.
    """
    src = _load_seed_module()
    # Validate before writing so a bad seed never wipes the knowledge base.
    demo = CheckResponse.model_validate(src.DEMO_RESULT)

    with Session(engine) as session:
        session.exec(delete(AllergenTerm))
        session.exec(delete(Allergen))
        session.flush()

        keys = set()
        for a in src.ALLERGENS:
            session.add(Allergen(**a))
            keys.add(a["key"])
        session.flush()

        seen: set[tuple[str, str]] = set()
        for t in src.TERMS:
            term = t["term"].strip().lower()
            pair = (t["allergen_key"], term)
            if t["allergen_key"] not in keys or pair in seen:
                log.warning("Skipping seed term %s", pair)
                continue
            seen.add(pair)
            session.add(AllergenTerm(**{**t, "term": term}))

        session.merge(CachedResult(key=DEMO_KEY, payload_json=demo.model_dump_json()))
        session.commit()
        log.info("Seeded %d allergens, %d terms", len(keys), len(seen))


def load_demo(session: Session) -> CheckResponse | None:
    row = session.get(CachedResult, DEMO_KEY)
    return CheckResponse.model_validate(json.loads(row.payload_json)) if row else None
