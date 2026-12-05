from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.config import get_settings
from app.db import get_session, load_demo
from app.errors import APIError
from app.models import Allergen
from app.schemas import AllergenOut, CheckResponse, HealthResponse, StatsResponse
from app.services.ai_loader import AI_MODE
from app.services.stats import get_stats

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", model=get_settings().gemini_model, ai_mode=AI_MODE)


@router.get("/allergens", response_model=list[AllergenOut])
def allergens(session: Session = Depends(get_session)) -> list[AllergenOut]:
    rows = session.exec(select(Allergen).order_by(Allergen.sort_order)).all()
    return [AllergenOut.model_validate(r, from_attributes=True) for r in rows]


@router.get("/stats", response_model=StatsResponse)
def stats(session: Session = Depends(get_session)) -> StatsResponse:
    return get_stats(session)


@router.get("/demo", response_model=CheckResponse)
def demo(session: Session = Depends(get_session)) -> CheckResponse:
    """Served from SQLite only. Works even when Gemini is down or the key is missing."""
    result = load_demo(session)
    if result is None:
        raise APIError(404, "DEMO_NOT_FOUND", "The sample result is not available.")
    return result
