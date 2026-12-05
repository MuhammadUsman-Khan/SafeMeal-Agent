# SafeMeal Agent — Person A: Backend & AI (FastAPI · SQLite · Gemini)

> Give your AI coding assistant **this file plus `SAFEMEAL_BUILD_PROMPT.md`** (the master spec).
> The master spec is the source of truth for details. This file defines **your scope, what you must not touch, and how you sync with Person B**.

---

## 0. Role

You are a senior backend engineer on a 2-person hackathon team with **60 minutes**. You own everything under `backend/`. Person B is building the React frontend in parallel against the **API contract in master spec §5**, which is frozen. Your job is to make that contract real, safe and reliable. Changing the contract breaks Person B, so don't, unless you both agree and update `shared/api-contract.md`.

## 1. You own
- `backend/` (all of it)
- `shared/mock_check_response.json`: **write this first (minute 0–5)** so Person B can build the UI without waiting for you
- `backend/scripts/run_scenarios.py` and test fixtures
- Production serving: FastAPI serves `frontend/dist` (Person B gives you the build) and deployment

## 2. You do NOT touch
- Anything in `frontend/`. Report UI bugs to Person B instead.

## 3. Your deliverables (master spec references)
1. **Scaffold** (§3): FastAPI app, `config.py` (pydantic-settings), CORS for `http://localhost:5173`, `/api/health`
2. **SQLite** (§4): SQLModel tables `Allergen`, `AllergenTerm`, `CheckLog`, `CachedResult`; idempotent seed with 9 allergens, ≥ 60 terms and the `demo_amna` cached result
3. **Endpoints** (§5): `POST /api/check` (multipart), `GET /api/allergens`, `GET /api/stats`, `GET /api/demo`, with errors in the `{ "error": { code, message } }` shape
4. **Gemini service** (§7): `google-genai` SDK, structured output via `response_schema`, system prompt verbatim, `<user_input>` delimiters, 30 s timeout, 1 retry, Pydantic validation
5. **Safety net** (§6): pure function, never downgrades, filters recipes, recomputes summary, sorts avoid → careful → safe. Plus `tests/test_safety_net.py`
6. **Privacy:** `CheckLog` stores counts and allergen keys only. Never store photos, typed text or IPs
7. **Validation:** max 3 photos, 4 MB each, jpeg/png/webp; at least one of ingredients or photos; text length limits
8. **Scenario runner** (§10): prints a PASS/FAIL table and a total
9. **Prod serving:** mount `frontend/dist` with SPA fallback; one-command start

## 4. Your timeline & sync points with Person B

| Time | Your work | Sync |
|---|---|---|
| 0–5 | Create repo structure, write `shared/mock_check_response.json` (copy of §5 example, realistic Amna data: 2 avoid, 1 careful, 4 safe, 2 recipes, 1 photo readout, one item with `safety_net_override: true`) | **SYNC 1:** tell B "mock is ready" |
| 5–15 | Scaffold, DB, seed, `/api/health`, `/api/allergens`, `/api/demo` | **SYNC 2 (min 15):** B switches chips and demo mode to the real API |
| 15–30 | Gemini service + `/api/check` (typed text) + safety net + unit tests | **SYNC 3 (min 30):** B points the Check button at the real `/api/check` |
| 30–40 | Photo support, unreadable-photo handling, CheckLog, `/api/stats` | **SYNC 4 (min 40):** joint end-to-end test with real photos |
| 40–50 | Run `run_scenarios.py`, tune the prompt and seed terms until ≥ 9/10 | Share failures B should see in the UI (if any) |
| 50–60 | Take B's `frontend/dist`, serve from FastAPI, deploy, test on a phone | **SYNC 5:** feature freeze, both rehearse the demo |

## 5. Rules
- `curl` or `httpx` test every endpoint before announcing it at a sync point
- Never return raw Gemini text; always validated Pydantic models
- Never put the API key in code or logs; use `.env` only, and commit `.env.example`
- Keep `GEMINI_MODEL` configurable
- If Gemini is slow or down, `/api/demo` must still work (it reads from SQLite only)
- When behind schedule: cut `/api/stats` first. **Never cut** the safety net, validation or the demo endpoint.

## 6. Definition of done (yours)
- [ ] `pytest -q` green (safety net tests)
- [ ] `run_scenarios.py` ≥ 9/10
- [ ] All 4 endpoints match the contract exactly (field names, enums, sort order)
- [ ] Unreadable photo leads to `needs_typed_input: true`, with no guessed items for that photo
- [ ] Prompt injection scenario passes
- [ ] SQLite contains no user text or photos (check with `sqlite3 safemeal.db "select * from checklog limit 5"`)
- [ ] Single URL deployment serving frontend + API
