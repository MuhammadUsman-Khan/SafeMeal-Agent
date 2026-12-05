# SafeMeal Agent — Person A1: API, Database & Deployment (FastAPI · SQLite)

> Give your AI coding assistant **this file plus `SAFEMEAL_BUILD_PROMPT.md`** (the master spec).
> The backend is split between **A1 (you: API + data + deploy)** and **A2 (AI + safety logic)**. Person B builds the React frontend.

---

## 0. Role

You are a senior backend engineer on a 3-person hackathon team (A1, A2, B) with **60 minutes**. You own the **FastAPI skeleton, the SQLite layer, the HTTP endpoints, validation and deployment**. A2 owns the Gemini call and the safety net; you **call their functions** through the frozen interface in §3. Until A2 is ready, you use a stub, so nobody waits.

## 1. You own
```
backend/app/main.py           # app, CORS, routers, static frontend serving
backend/app/config.py         # pydantic-settings
backend/app/db.py             # engine, session, create_all, seeding mechanism
backend/app/models.py         # SQLModel tables (master spec §4)
backend/app/schemas.py        # API request/response models (master spec §5): write FIRST, then frozen
backend/app/routers/check.py  # POST /api/check
backend/app/routers/meta.py   # /api/health, /api/allergens, /api/stats, /api/demo
backend/app/services/stats.py # CheckLog writes + stats queries
backend/app/services/ai_stub.py
shared/mock_check_response.json
backend/requirements.txt, .env.example, README.md
Deployment
```

## 2. You do NOT touch
- `services/gemini.py`, `services/safety_net.py`, `seed_data.py` (terms list), `tests/`, `scripts/run_scenarios.py`: those are **A2's**.
- `frontend/`: that's **B's**.

## 3. Frozen interface between A1 and A2 (agree on it at minute 0, then don't change it)

```python
# app/schemas.py  (A1 writes, both import)
Rating = Literal["avoid", "careful", "safe"]
class Item(BaseModel): name, rating, reason, explanation, matched_allergens: list[str], source: Literal["typed","photo"], safety_net_override: bool = False
class PhotoReadout(BaseModel): photo_index: int, readable: bool, detected_text: str
class Recipe(BaseModel): title, uses: list[str], time_minutes: int, steps: list[str]
class Summary(BaseModel): avoid: int, careful: int, safe: int
class CheckResponse(BaseModel): summary, items, photo_readouts, needs_typed_input, needs_typed_input_message, recipes, general_note, latency_ms
class TermRule(BaseModel): allergen_key: str, term: str, severity: Literal["avoid","careful"], note: str

# app/services/gemini.py  (A2 implements)
async def analyze_food(
    allergen_labels: list[str],
    custom_needs: str | None,
    ingredients: str | None,
    photos: list[tuple[bytes, str]],          # (bytes, mime_type)
) -> CheckResponse                            # summary may be zeros; override flags False
# raises AIServiceError(code: str, message: str) on timeout / invalid output

# app/services/safety_net.py  (A2 implements, pure function)
def apply_safety_net(
    result: CheckResponse,
    selected_allergen_keys: list[str],
    terms: list[TermRule],
) -> tuple[CheckResponse, int]                # (fixed result with summary + sort, overrides_count)

# app/seed_data.py  (A2 owns the CONTENT, A1's db.py imports it)
ALLERGENS: list[dict]     # key, label, icon, sort_order
TERMS: list[dict]         # allergen_key, term, severity, note
DEMO_RESULT: dict         # valid CheckResponse for demo_amna
```

**Stub until A2 delivers** (`services/ai_stub.py`): `analyze_food` returns `shared/mock_check_response.json` after 1.5 s, and `apply_safety_net` returns `(result, 0)`. In `routers/check.py`, import from the real modules inside `try/except ImportError` and fall back to the stub. When A2 says "ready", delete the fallback.

## 4. Your deliverables
1. **Schemas first (min 0–5):** write `schemas.py` and `shared/mock_check_response.json` (realistic Amna data: 2 avoid, 1 careful, 4 safe, 2 recipes, 1 photo readout, one item with `safety_net_override: true`). Push them, then tell A2 and B.
2. **Scaffold:** FastAPI, `config.py` (`GEMINI_API_KEY`, `GEMINI_MODEL`, `DB_PATH`, `CORS_ORIGINS`), CORS, `/api/health`
3. **SQLite:** models from master spec §4; idempotent seed on startup that reads `seed_data.py` (until A2 fills it, seed 3 allergens and a few terms yourself in a placeholder)
4. **`GET /api/allergens`**, sorted by `sort_order`
5. **`GET /api/demo`**: reads `CachedResult("demo_amna")` from SQLite and never calls Gemini
6. **`POST /api/check`** orchestration:
   - Multipart parse: `allergens` (repeat field), `custom_needs` ≤ 200 chars, `ingredients` ≤ 1000 chars, `photos` ≤ 3 files, jpeg/png/webp, ≤ 4 MB each
   - At least one of ingredients or photos, otherwise 422 `{ "error": { "code": "EMPTY_INPUT", "message": "..." } }`
   - Map allergen keys to labels from the DB, then `analyze_food(...)`
   - Load `TermRule`s for the **selected** allergens from the DB, then `apply_safety_net(...)`
   - Set `latency_ms`, write the `CheckLog` (counts + keys only, **no text, no photos**), return
   - `AIServiceError` → 502 with the error shape; anything else → 500 with a generic message (log the details server-side)
7. **`GET /api/stats`:** total_checks, items_checked, avoid_flagged, safety_net_overrides, top_allergens
8. **Global error handler** so every error uses `{ "error": { code, message } }`
9. **Production:** mount `frontend/dist` at `/` with SPA fallback (any non-`/api` path returns `index.html`); one start command; deploy (Render, Railway or Cloud Run); `GEMINI_API_KEY` set as a secret env var

## 5. Timeline & sync points

| Time | Your work | Sync |
|---|---|---|
| 0–5 | `schemas.py`, `shared/mock_check_response.json`, folder structure | **SYNC 1:** A2 and B unblocked |
| 5–15 | Scaffold, config, models, DB seed, `/api/health`, `/api/allergens`, `/api/demo` | **SYNC 2 (min 15):** B uses real chips + demo |
| 15–25 | `/api/check` with validation, the stub and error shapes | **SYNC 3 (min 25):** B calls `/api/check` (stub data) |
| 25–35 | Swap the stub for A2's real modules, CheckLog, `/api/stats` | **SYNC 4 (min 35):** real Gemini end-to-end with A2 + B |
| 35–50 | Hardening: edge cases (no allergens, huge file, wrong type), README, deploy dry run | Support A2's scenario runs |
| 50–60 | Serve B's `frontend/dist`, deploy, test on a phone | **SYNC 5:** feature freeze, rehearse |

## 6. Definition of done
- [ ] All endpoints match the master spec §5 contract exactly
- [ ] Validation errors return friendly 4xx in the standard error shape
- [ ] `/api/demo` works with `GEMINI_API_KEY` unset
- [ ] `CheckLog` rows contain no user text or photos
- [ ] Seed is idempotent (restarting doesn't duplicate rows)
- [ ] One deployed URL serves frontend + API; the key is never in code or the frontend
