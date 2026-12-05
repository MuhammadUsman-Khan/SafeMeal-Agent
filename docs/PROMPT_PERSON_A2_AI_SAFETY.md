# SafeMeal Agent — Person A2: AI Quality & Safety Engine (Gemini · Python)

> Give your AI coding assistant **this file plus `SAFEMEAL_BUILD_PROMPT.md`** (the master spec).
> The backend is split between **A1 (API + data + deploy)** and **A2 (you: AI + safety logic)**. Person B builds the React frontend.

---

## 0. Role

You are a senior AI/ML engineer on a 3-person hackathon team (A1, A2, B) with **60 minutes**. You own **the brain of the product**: the Gemini prompt and call, the deterministic safety net, the allergen knowledge, and proof that it all works (tests + scenarios). The original spec calls this **"the most important role"**. Wrong ratings lose the hackathon; a cautious, well-tested engine wins it.

You write **pure Python modules** behind a frozen interface. You do not write FastAPI routes. A1 calls your functions from the endpoint.

## 1. You own
```
backend/app/services/gemini.py       # prompt, Gemini call, parsing, AIServiceError
backend/app/services/safety_net.py   # deterministic rule engine (pure function)
backend/app/seed_data.py             # ALLERGENS, TERMS (≥ 60), DEMO_RESULT content
backend/tests/test_safety_net.py     # unit tests, no network
backend/scripts/run_scenarios.py     # 10 live scenarios → PASS/FAIL table
backend/scripts/try_ai.py            # CLI to test analyze_food without the server
backend/scripts/fixtures/            # blurry.jpg, biscuit_label.jpg, peanut_butter.jpg
```

## 2. You do NOT touch
- `main.py`, `db.py`, `models.py`, `schemas.py`, `routers/`: these are **A1's**. If you need a schema change, ask A1, since B depends on it too.
- `frontend/`: that's **B's**.

## 3. Frozen interface (agreed with A1 at minute 0)

```python
# You IMPORT these from app/schemas.py (A1 writes them at min 0–5):
#   Item, PhotoReadout, Recipe, Summary, CheckResponse, TermRule

# app/services/gemini.py
class AIServiceError(Exception):
    def __init__(self, code: str, message: str): ...

async def analyze_food(
    allergen_labels: list[str],
    custom_needs: str | None,
    ingredients: str | None,
    photos: list[tuple[bytes, str]],          # (bytes, mime_type)
) -> CheckResponse                            # summary may be zeros; override flags False

# app/services/safety_net.py
def apply_safety_net(
    result: CheckResponse,
    selected_allergen_keys: list[str],
    terms: list[TermRule],
) -> tuple[CheckResponse, int]                # (fixed result, overrides_count)

# app/seed_data.py
ALLERGENS: list[dict]   # key, label, icon, sort_order   (9 allergens, see master spec §4)
TERMS: list[dict]       # allergen_key, term, severity ("avoid"|"careful"), note
DEMO_RESULT: dict       # a valid CheckResponse for the Amna demo
```

Until A1's `schemas.py` lands (minute 5), start writing the system prompt, the term list and the test cases.

## 4. Your deliverables

### 4.1 Gemini service (`gemini.py`), per master spec §7
- `from google import genai` / `from google.genai import types`; client created once from `GEMINI_API_KEY`
- Model from `GEMINI_MODEL` (default `gemini-2.5-flash`)
- Internal Pydantic `GeminiResult` (CheckResponse minus `summary`, `safety_net_override`, `latency_ms`) used as `response_schema`, with `response_mime_type="application/json"` and `temperature=0.2`
- System prompt from master spec §7 (verbatim as a starting point; you own tuning it)
- User content uses `<user_allergies>`, `<user_custom_needs>`, `<user_input>` delimiters; **escape `<` and `>` in user text** so it cannot close the tags
- Image parts: `types.Part.from_bytes(data=..., mime_type=...)`, in order, with "Photo indexes start at 1"
- Use the async client (`client.aio.models.generate_content`) with a 30 s timeout (`asyncio.wait_for`)
- **One retry** on timeout or validation failure, then `raise AIServiceError("AI_UNAVAILABLE", "...")`
- Post-process: force `needs_typed_input=True` if any photo has `readable=False` and no typed ingredients; make sure `general_note` mentions checking packages and cross-contamination

### 4.2 Safety net (`safety_net.py`), per master spec §6
- Pure, deterministic, no I/O
- Normalise: lowercase, strip punctuation; match `\bterm\b` against the item name + its reason + any photo readout text attributed to the item
- Severity order `safe < careful < avoid`; **only upgrade, never downgrade**; on upgrade set `safety_net_override=True`, append the term's `note` to `reason`, and add the allergen key to `matched_allergens`
- Remove recipes whose `uses` reference any non-safe item (case-insensitive name match, also partial: "rice" in "basmati rice")
- Recompute `summary`; sort items avoid → careful → safe (stable sort)
- Return `(result, overrides_count)`

### 4.3 Allergen knowledge (`seed_data.py`)
- 9 allergens with labels and lucide icon names
- **≥ 60 terms** (master spec §4 lists the minimum). Add common food-bank items too: condensed milk, evaporated milk, milk chocolate, custard powder, instant noodles (wheat), soy sauce (soy + wheat), peanut oil, sesame oil, fish sauce, worcestershire (fish)
- Every term has a short, plain `note` ("Whey is a protein from milk.")
- `DEMO_RESULT`: hand-craft the Amna demo (peanut + lactose; rice, lentils, canned tuna, cooking oil, peanut butter, biscuits with milk powder & soy lecithin), with 2 recipes and 1 safety-net override

### 4.4 Tests & proof
- `tests/test_safety_net.py` (no network): whey→milk, casein→milk, lecithin→careful, tahini→sesame, semolina→gluten, "rye" does NOT match "dryer", never-downgrade, recipe filtering, no selected allergens = no change, summary recomputed correctly
- `scripts/try_ai.py`: `python scripts/try_ai.py --allergens peanut,milk --text "rice, peanut butter" [--photo path]` prints the pretty JSON after the safety net. This is how you iterate on the prompt **without** the server
- `scripts/run_scenarios.py`: the 10 scenarios in master spec §10, run against the live server (`POST /api/check`). Prints a table and the total, e.g. `10/10 passed`. **Screenshot the result for the pitch.**

## 5. Timeline & sync points

| Time | Your work | Sync |
|---|---|---|
| 0–5 | Agree the interface with A1; draft the system prompt + term list | **SYNC 1:** receive `schemas.py` |
| 5–15 | `safety_net.py` + its unit tests (green), `seed_data.py` with ALLERGENS + TERMS | Tell A1 "seed data ready" |
| 15–25 | `gemini.py` (typed text), `try_ai.py`, iterate the prompt on scenarios 1–7 | — |
| 25–35 | Photos + unreadable handling, injection hardening, `DEMO_RESULT` | **SYNC 4 (min 35):** A1 swaps the stub for your modules; end-to-end with B |
| 35–50 | `run_scenarios.py`, tune prompt and terms until ≥ 9/10 (target 10/10) | Report UI-visible issues to B |
| 50–60 | Freeze the prompt. Prepare 2 clean demo photos + scenario screenshot | **SYNC 5:** feature freeze, rehearse |

## 6. Prompt-tuning rules
- Change one thing at a time, then re-run the failing scenario **and** one passing one
- Prefer adding a **term to the safety net** over making the prompt longer: deterministic beats probabilistic
- If a rating is borderline, make it stricter (careful), not looser
- Keep a short `PROMPT_CHANGELOG.md` (what changed and why), so the judges' "how do you ensure safety?" answer comes for free

## 7. Definition of done
- [ ] `pytest -q` green
- [ ] `run_scenarios.py` ≥ 9/10 (screenshot saved)
- [ ] Prompt injection scenario passes
- [ ] Blurry photo returns `needs_typed_input=True` and no guessed items for it
- [ ] Recipes never contain non-safe items, even after the safety net upgrades something
- [ ] `analyze_food` never returns unvalidated data and never leaks the API key in errors or logs
- [ ] Demo photos tested 3 times with stable results
