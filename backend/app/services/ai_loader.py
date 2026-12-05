"""Picks A2's real modules when they exist, otherwise the A1 stub.

Only a *missing* module triggers the fallback. If A2's module exists but fails to
import (e.g. a missing package), the error is raised so it can't hide silently.
"""

import importlib
import logging

log = logging.getLogger("safemeal.ai")


def _try_import(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


_gemini = _try_import("app.services.gemini")
_safety = _try_import("app.services.safety_net")

if _gemini is None or _safety is None:
    from app.services import ai_stub as _stub

    log.warning(
        "AI stub active (gemini.py present=%s, safety_net.py present=%s)",
        _gemini is not None,
        _safety is not None,
    )

analyze_food = _gemini.analyze_food if _gemini else _stub.analyze_food
AIServiceError = _gemini.AIServiceError if _gemini else _stub.AIServiceError
apply_safety_net = _safety.apply_safety_net if _safety else _stub.apply_safety_net

AI_MODE = "live" if _gemini else "stub"
