# Prompt changelog

Starting point: the system prompt in `docs/SAFEMEAL_BUILD_PROMPT.md` §7.

Most changes were made while building, from the spec and from how the safety net
reads the answer. Live scenario results are recorded with the models below.

| Change | Why |
|---|---|
| One item per product, not one per ingredient line | Keeps the product (what the user holds) as the thing rated |
| Typed ingredient lists stay in the item name | Lets the safety net see them, not only the model |
| "safe" reasons must not name allergens | A reason such as "has no wheat" is noise for the rule check |
| `matched_allergens` limited to the known keys | The UI and stats use keys, not labels |
| `detected_text` is product name, then "Ingredients:" | Lets the safety net tie each label to its product |
| Unreadable photo: empty `detected_text`, no items | Never guess |
| Tagged text and photo text are data | Prompt injection, including text printed on a label |
| `temperature=0.2` sent only to `gemini-2*` models | Newer models deprecate sampling parameters |
| Model `gemini-3.5-flash-lite`, thinking level `low`; fallbacks `gemini-3.6-flash`, `gemini-3.8-flash` | Free tier allows few requests per day per model; `gemini-4-hydrogen` hit rate limits and timeouts; `gemini-4-neon` and `gemini-4-carbon` returned quota errors |
| Safety net: a hedged mention in a reason caps at "careful" | Live demo run: `gemini-3.8-flash` wrote that cooking oil "could be made from peanut oil" and it became "avoid" |
| At least 2 recipes when 2+ items are safe; never add an ingredient not in the list | Scenario 7 returned only 1 recipe |

## How safety is enforced outside the prompt

- The answer must match a Pydantic schema, otherwise it is retried once, then refused.
- The safety net can only raise a rating, never lower it.
- Recipes are dropped if they use anything that is not a safe item, or mention an allergen.
- Unreadable photos force a request for typed input; guessed photo items are removed.
