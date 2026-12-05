"""Anonymous usage stats. Stores counts and allergen keys only."""

import logging
from collections import Counter

from sqlmodel import Session, func, select

from app.models import Allergen, CheckLog
from app.schemas import CheckResponse, StatsResponse, TopAllergen

log = logging.getLogger("safemeal.stats")


def record_check(
    session: Session,
    allergen_keys: list[str],
    result: CheckResponse,
    overrides: int,
    used_photo: bool,
) -> None:
    """Never let a stats failure break the user's answer."""
    try:
        session.add(
            CheckLog(
                allergen_keys=",".join(sorted(set(allergen_keys))),
                item_count=len(result.items),
                avoid_count=result.summary.avoid,
                careful_count=result.summary.careful,
                safe_count=result.summary.safe,
                safety_net_overrides=overrides,
                used_photo=used_photo,
                latency_ms=result.latency_ms,
            )
        )
        session.commit()
    except Exception:
        session.rollback()
        log.exception("Failed to record check stats")


def get_stats(session: Session, top_n: int = 5) -> StatsResponse:
    totals = session.exec(
        select(
            func.count(CheckLog.id),
            func.coalesce(func.sum(CheckLog.item_count), 0),
            func.coalesce(func.sum(CheckLog.avoid_count), 0),
            func.coalesce(func.sum(CheckLog.safety_net_overrides), 0),
        )
    ).one()

    counter: Counter[str] = Counter()
    for keys in session.exec(select(CheckLog.allergen_keys)).all():
        counter.update(k for k in keys.split(",") if k)

    labels = {a.key: a.label for a in session.exec(select(Allergen)).all()}
    top = [
        TopAllergen(key=k, label=labels.get(k, k), count=c)
        for k, c in counter.most_common(top_n)
    ]

    return StatsResponse(
        total_checks=totals[0],
        items_checked=totals[1],
        avoid_flagged=totals[2],
        safety_net_overrides=totals[3],
        top_allergens=top,
    )
