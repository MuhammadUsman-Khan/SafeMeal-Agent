# SafeMeal Agent

Your safe meal agent. Know what's in your bag, know what's safe, know what to cook.

**Stack:** React (Vite + TypeScript + Tailwind) · FastAPI · SQLite · Google Gemini

## Team docs — who reads what

Every member gives their AI assistant **two files**: the master spec + their own role file.

| Member | Files |
|---|---|
| Everyone | [`docs/SAFEMEAL_BUILD_PROMPT.md`](docs/SAFEMEAL_BUILD_PROMPT.md) (master spec) |
| A1 — API, Database & Deploy | [`docs/PROMPT_PERSON_A1_API_DATA.md`](docs/PROMPT_PERSON_A1_API_DATA.md) |
| A2 — AI Quality & Safety Engine | [`docs/PROMPT_PERSON_A2_AI_SAFETY.md`](docs/PROMPT_PERSON_A2_AI_SAFETY.md) |
| B — Frontend & UX | [`docs/PROMPT_PERSON_B_FRONTEND.md`](docs/PROMPT_PERSON_B_FRONTEND.md) |
| (2-person team only) Full backend | [`docs/PROMPT_PERSON_A_BACKEND.md`](docs/PROMPT_PERSON_A_BACKEND.md) |

## Rules
- Only edit files in your own area (see your role file).
- Never commit `.env` or API keys.
- Sync points are at minutes 5, 15, 25/30, 35/40 and 55.
