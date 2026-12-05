# SafeMeal Agent — Person B: Frontend & UX (React · Vite · TypeScript · Tailwind)

> Give your AI coding assistant **this file plus `SAFEMEAL_BUILD_PROMPT.md`** (the master spec).
> The master spec is the source of truth for details. This file defines **your scope, what you must not touch, and how you sync with Person A**.

---

## 0. Role

You are a senior frontend engineer and product designer on a 2-person hackathon team with **60 minutes**. You own everything under `frontend/`. Person A is building the FastAPI backend in parallel. **Do not wait for the backend:** build against the mock response first, then switch to the real API at the sync points. The API contract in master spec §5 is frozen; if you need a change, agree with Person A first.

Your goal: the app should look and feel like a **polished, trustworthy health product** on a phone. Judges will see this screen more than anything else.

## 1. You own
- `frontend/` (all of it)
- `frontend/src/types.ts`, which mirrors the backend schemas exactly (master spec §5)
- Demo UX, visual polish and mobile testing

## 2. You do NOT touch
- Anything in `backend/`. Report API bugs or contract mismatches to Person A.

## 3. Mock-first workflow
1. Until SYNC 1, use the inline example from master spec §5 as a temporary mock.
2. After SYNC 1, import `shared/mock_check_response.json`.
3. In `src/api/client.ts`, add a flag `const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true"`. With the mock on, `checkFood()` waits 2 s (to show the loading state) and returns the mock.
4. `vite.config.ts`: proxy `/api` → `http://localhost:8000`.
5. Hard-code a temporary allergen list (peanut, milk, soy, gluten, sesame, egg, tree_nut, fish, shellfish) until `/api/allergens` is ready at SYNC 2.

## 4. Your deliverables (master spec §8)
1. **Scaffold:** Vite React TS, Tailwind v4 (`@tailwindcss/vite`), `framer-motion`, `lucide-react`, `react-router-dom`; design tokens from §8 as CSS variables
2. **Input flow:** Header → AllergyPicker (chips + "Other need") → IngredientInput (textarea + parsed pills) → PhotoUploader (max 3, thumbnails, **client-side compression to 1280 px JPEG 0.8**) → sticky **Check my food** button (disabled with no input)
3. **LoadingState:** skeleton cards + rotating messages every 1.5 s
4. **Results:** SummaryBar (animated counters) → PhotoReadout (highlight allergen words) → ResultCards (stagger animation, rating pill with icon + text, expandable "What is this?", "Safety check" shield badge when `safety_net_override`) → RecipeCards (time, "Uses" pills, numbered steps) → "Check another bag"
5. **Disclaimer:** always visible on results and in the footer
6. **Errors:** ErrorBanner with Retry; when `needs_typed_input`, show the message, then scroll to and focus the textarea
7. **Demo mode:** `?demo=1` loads `/api/demo`; after 2 failed API calls, offer "Show sample result"
8. **`/impact` page:** cards and a simple bar list from `/api/stats`, linked from the footer
9. **Accessibility:** labels, `aria-live="polite"` on results, focus rings, colour is never the only signal, tap targets ≥ 44 px
10. **Copy:** all strings in `src/strings.ts` (English only)

## 5. Your timeline & sync points with Person A

| Time | Your work | Sync |
|---|---|---|
| 0–5 | Scaffold Vite + Tailwind + deps, tokens, `types.ts`, `client.ts` with the mock flag | **SYNC 1:** receive `shared/mock_check_response.json` |
| 5–15 | Header, AllergyPicker, IngredientInput, CheckButton, layout | **SYNC 2 (min 15):** chips from `/api/allergens`, demo from `/api/demo` |
| 15–30 | LoadingState, SummaryBar, ResultCard, RecipeCard, Disclaimer, all on the mock | **SYNC 3 (min 30):** switch Check to the real `/api/check` (typed text) |
| 30–40 | PhotoUploader + compression + PhotoReadout, ErrorBanner, needs_typed_input UX | **SYNC 4 (min 40):** joint end-to-end test with real photos |
| 40–50 | `/impact` page, animations, polish at 375 px, demo mode fallback | Fix anything A reports from scenario runs |
| 50–55 | `npm run build` and hand `frontend/dist` to A (or commit it) | **SYNC 5:** feature freeze |
| 55–60 | Test the live URL on a real phone, then rehearse the demo with A | — |

## 6. Rules
- Build every component against `types.ts`, and never use `any` for API data
- Never call Gemini or hold an API key in the frontend; talk to `/api/*` only
- Mobile-first: design at 375 px, centre at `max-w-[480px]` on desktop
- No layout jump while loading (skeletons sized like the real cards)
- When behind schedule, cut in this order: `/impact` page → expandable explanations → animations. **Never cut** the disclaimer, error and needs_typed_input handling, or demo mode.

## 7. Definition of done (yours)
- [ ] Typed-only, photo-only and mixed inputs work against the real API
- [ ] Results render in backend order (avoid → careful → safe) with a correct summary
- [ ] Safety-check badge is visible on overridden items
- [ ] Unreadable photo makes the UI ask for typed ingredients
- [ ] `?demo=1` works even with the backend's Gemini key missing
- [ ] Looks great on a real phone at 375 px; Lighthouse accessibility ≥ 90
- [ ] `npm run build` passes with no TypeScript errors
