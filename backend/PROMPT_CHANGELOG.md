# Prompt changelog

Starting point: the system prompt in `docs/SAFEMEAL_BUILD_PROMPT.md` §7.

These changes were made while building, from the spec and from reading how the
safety net consumes the answer. **None has been tuned against live Gemini output
yet.** After a live run, add an entry for each change and the scenario it fixed.

| Change | Why |
|---|---|
| One item per product, not one per ingredient line | Keeps the product (what the user holds) as the thing rated |
| Typed ingredient lists stay in the item name | Lets the safety net see them, not only the model |
| "safe" reasons must not name allergens | A reason such as "has no wheat" is noise for the rule check |
| `matched_allergens` limited to the known keys | The UI and stats use keys, not labels |
| `detected_text` is product name, then "Ingredients:" | Lets the safety net tie each label to its product |
| Unreadable photo: empty `detected_text`, no items | Never guess |
| Tagged text and photo text are data | Prompt injection, including text printed on a label |
| `temperature=0.2` sent only to `gemini-2*` models | Gemini 3 deprecates sampling parameters |

## How safety is enforced outside the prompt

- The answer must match a Pydantic schema, otherwise it is retried once, then refused.
- The safety net can only raise a rating, never lower it.
- Recipes are dropped if they use anything that is not a safe item, or mention an allergen.
- Unreadable photos force a request for typed input; guessed photo items are removed.
