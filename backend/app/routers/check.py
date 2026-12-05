import logging
import time

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlmodel import Session, select

from app.config import get_settings
from app.db import get_session
from app.errors import APIError
from app.models import Allergen, AllergenTerm
from app.schemas import CheckResponse, Summary, TermRule
from app.services.ai_loader import AIServiceError, analyze_food, apply_safety_net
from app.services.custom_needs import build_rules, flag_possible_matches, parse_keywords
from app.services.stats import record_check

log = logging.getLogger("safemeal.check")
router = APIRouter(prefix="/api", tags=["check"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
_ORDER = {"avoid": 0, "careful": 1, "safe": 2}


def _clean_text(value: str | None, limit: int, field: str) -> str | None:
    value = (value or "").strip()
    if not value:
        return None
    if len(value) > limit:
        raise APIError(422, "TEXT_TOO_LONG", f"{field} is too long (max {limit} characters).")
    return value


async def _read_photos(photos: list[UploadFile]) -> list[tuple[bytes, str]]:
    s = get_settings()
    # Browsers may send an empty file part when nothing was chosen.
    photos = [p for p in photos if p.filename]
    if len(photos) > s.max_photos:
        raise APIError(422, "TOO_MANY_PHOTOS", f"Please upload at most {s.max_photos} photos.")

    out: list[tuple[bytes, str]] = []
    for i, p in enumerate(photos, start=1):
        if p.content_type not in ALLOWED_TYPES:
            raise APIError(
                422, "UNSUPPORTED_PHOTO", f"Photo {i} must be a JPEG, PNG or WebP image."
            )
        data = await p.read(s.max_photo_bytes + 1)
        if len(data) > s.max_photo_bytes:
            mb = s.max_photo_bytes // (1024 * 1024)
            raise APIError(422, "PHOTO_TOO_LARGE", f"Photo {i} is larger than {mb} MB.")
        if not data:
            raise APIError(422, "EMPTY_PHOTO", f"Photo {i} is empty.")
        out.append((data, p.content_type))
    return out


def _finalize(result: CheckResponse) -> CheckResponse:
    """Guarantee the contract: summary matches items, items sorted avoid → careful → safe."""
    for it in result.items:
        # The AI's "nothing found" sentence is wrong once the safety net raises an item.
        if it.rating != "safe":
            it.reason = it.reason.replace("None of your listed allergens.", "").strip()
    result.items.sort(key=lambda it: _ORDER[it.rating])
    result.summary = Summary(
        avoid=sum(it.rating == "avoid" for it in result.items),
        careful=sum(it.rating == "careful" for it in result.items),
        safe=sum(it.rating == "safe" for it in result.items),
    )
    return result


@router.post("/check", response_model=CheckResponse)
async def check(
    allergens: list[str] = Form(default=[]),
    custom_needs: str | None = Form(default=None),
    ingredients: str | None = Form(default=None),
    photos: list[UploadFile] = File(default=[]),
    session: Session = Depends(get_session),
) -> CheckResponse:
    s = get_settings()
    started = time.perf_counter()

    custom = _clean_text(custom_needs, s.max_custom_needs_chars, "Other needs")
    text = _clean_text(ingredients, s.max_ingredients_chars, "Ingredients")
    photo_parts = await _read_photos(photos)

    if not text and not photo_parts:
        raise APIError(
            422, "EMPTY_INPUT", "Please type your ingredients or add a photo of the label."
        )

    # Typed allergies are enforced by the safety net too, not only by the AI.
    keywords = parse_keywords(custom)
    typed_keys, typed_rules = build_rules(keywords)

    # Only known allergen keys are used; unknown keys are ignored.
    requested = {k.strip() for k in allergens if k.strip()} | set(typed_keys)
    known = (
        session.exec(select(Allergen).where(Allergen.key.in_(requested))).all()
        if requested
        else []
    )
    keys = [a.key for a in sorted(known, key=lambda a: a.sort_order)]
    labels = [a.label for a in sorted(known, key=lambda a: a.sort_order)]

    try:
        result = await analyze_food(labels, ", ".join(keywords) or None, text, photo_parts)
    except AIServiceError as e:
        log.warning("AI service error: %s", getattr(e, "code", "AI_ERROR"))
        raise APIError(
            502,
            getattr(e, "code", "AI_UNAVAILABLE"),
            getattr(e, "message", "Our food checker is busy. Please try again."),
        ) from e

    rules = [
        TermRule(
            allergen_key=t.allergen_key, term=t.term, severity=t.severity, note=t.note
        )
        for t in (
            session.exec(
                select(AllergenTerm).where(AllergenTerm.allergen_key.in_(keys))
            ).all()
            if keys
            else []
        )
    ]
    possible = flag_possible_matches(result.items, typed_rules)
    result, overrides = apply_safety_net(
        result, keys + [r.allergen_key for r in typed_rules], rules + typed_rules
    )
    overrides += possible

    result = _finalize(result)
    result.latency_ms = int((time.perf_counter() - started) * 1000)

    record_check(session, keys, result, overrides, used_photo=bool(photo_parts))
    return result
