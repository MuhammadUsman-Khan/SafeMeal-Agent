"""Stand-ins for A2's modules so the API works before gemini.py / safety_net.py exist.

Owned by A1. Same signatures as the frozen interface. routers/check.py uses these
only when the real modules are missing.
"""

import asyncio

from app.config import REPO_DIR
from app.schemas import CheckResponse, TermRule

_MOCK = REPO_DIR / "shared" / "mock_check_response.json"


class AIServiceError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


async def analyze_food(
    allergen_labels: list[str],
    custom_needs: str | None,
    ingredients: str | None,
    photos: list[tuple[bytes, str]],
) -> CheckResponse:
    await asyncio.sleep(1.5)  # lets the frontend show its loading state
    return CheckResponse.model_validate_json(_MOCK.read_text(encoding="utf-8"))


def apply_safety_net(
    result: CheckResponse,
    selected_allergen_keys: list[str],
    terms: list[TermRule],
) -> tuple[CheckResponse, int]:
    return result, 0
