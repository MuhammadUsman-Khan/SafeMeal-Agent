"""Deterministic safety net (master spec §6). Owned by A2.

Pure and I/O free. It re-checks the AI's ratings against the allergen terms and
may only make them stricter.

Text checked for each item: its name, its reason and the label text of the photo
that shows that product.

Two kinds of text are skipped so that obviously fine foods are not flagged:
  * compound plant foods that merely contain a trigger word ("coconut milk" for
    milk, "rice flour" for gluten);
  * negated mentions in the AI's *reason* only ("contains no wheat"). Names and
    label text are never read as negations.

A guess in the reason ("could be made from peanut oil") raises an item to
"careful" at most: it is a doubt, not a listed ingredient.
"""

import re
import unicodedata

from app.schemas import CheckResponse, Item, PhotoReadout, Recipe, Summary, TermRule

_RANK = {"safe": 0, "careful": 1, "avoid": 2}
_STAPLES = {"water", "salt", "pepper", "black pepper", "salt and pepper"}

_HEDGE = re.compile(
    r"\b(?:may|might|could|some|sometimes|check|checked|if|unless|possibly|possible|"
    r"unknown|unsure|not sure|not specified)\b"
)

# Phrases removed before matching the terms of one allergen. Keep this list short
# and unambiguous: every entry is something the safety net will NOT flag.
_NOT_THIS_ALLERGEN: dict[str, tuple[str, ...]] = {
    "milk": (
        "peanut butter", "almond butter", "cashew butter", "cocoa butter", "shea butter",
        "apple butter", "sunflower butter", "butter bean", "coconut milk", "coconut cream",
        "almond milk", "soy milk", "soya milk", "oat milk", "rice milk", "cream of tartar",
    ),
    "gluten": (
        "rice flour", "corn flour", "maize flour", "gram flour", "chickpea flour",
        "almond flour", "coconut flour", "potato flour", "tapioca flour", "rice noodles",
        "rice vermicelli",
    ),
}


def _normalise(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"['’`]", "", text.lower())  # za'atar -> zaatar
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def _pattern(term: str) -> str:
    """Regex source for a normalised term, including simple plurals."""
    if len(term) > 2 and term.endswith("y") and term[-2] not in "aeiou":
        return rf"\b{re.escape(term[:-1])}(?:y|ys|ies)\b"
    return rf"\b{re.escape(term)}(?:s|es)?\b"


def _contains(text: str, term: str) -> bool:
    return bool(term) and re.search(_pattern(term), text) is not None


def _mask(text: str, allergen_key: str) -> str:
    for phrase in _NOT_THIS_ALLERGEN.get(allergen_key, ()):
        text = re.sub(_pattern(phrase), " | ", text)
    return text


def _read_reason(reason: str, terms: list[str]) -> tuple[str, str]:
    """Normalise the reason clause by clause and drop "no X" / "X free" mentions.

    Returns (definite clauses, hedged clauses).
    """
    if not terms:
        return "", ""
    longest_first = sorted(set(terms), key=len, reverse=True)
    any_term = "(?:" + "|".join(_pattern(t) for t in longest_first) + ")"
    negator = (
        r"\b(?:no|without|free of|free from|does not contain|doesnt contain|"
        r"do not contain|dont contain|contains no|not contain)\b"
    )
    listed = rf"(?:any |added )?{any_term}(?:(?: {any_term})* (?:or|nor) {any_term})?"

    definite, hedged = [], []
    for clause in re.split(r"[.;:!?]|\bbut\b", reason, flags=re.IGNORECASE):
        text = _normalise(clause)
        text = re.sub(rf"{negator} {listed}", " | ", text)
        text = re.sub(rf"{any_term} free\b", " | ", text)
        (hedged if _HEDGE.search(text) else definite).append(text)
    return " | ".join(definite), " | ".join(hedged)


def _hits(texts: list[str], rules: list[TermRule]) -> list[TermRule]:
    """Rules whose term appears in any of the (already normalised) texts."""
    found = []
    for rule in rules:
        term = _normalise(rule.term)
        if any(_contains(_mask(t, rule.allergen_key), term) for t in texts):
            found.append(rule)
    # "milk powder" makes the plain "milk" hit of the same allergen redundant.
    return [
        r for r in found
        if not any(
            o is not r
            and o.allergen_key == r.allergen_key
            and _RANK[o.severity] >= _RANK[r.severity]
            and _normalise(o.term) != _normalise(r.term)
            and _contains(_normalise(o.term), _normalise(r.term))
            for o in found
        )
    ]


def _attribute_labels(
    items: list[Item], readouts: list[PhotoReadout]
) -> tuple[dict[int, list[str]], list[str]]:
    """Work out which photo label belongs to which item.

    Returns ({item index: [label texts]}, [label texts that no product claimed]).
    An item that is only an entry *inside* an ingredient list does not inherit
    the rest of that list.
    """
    labels = [
        (_normalise(r.detected_text), r.detected_text)
        for r in readouts
        if r.readable and r.detected_text.strip()
    ]
    photo_items = [i for i, it in enumerate(items) if it.source == "photo"]
    if not labels or not photo_items:
        return {}, [text for text, _ in labels]
    if len(labels) == 1 and len(photo_items) == 1:
        return {photo_items[0]: [labels[0][0]]}, []

    owned: dict[int, list[str]] = {}
    claimed: set[int] = set()
    # 1. The product name appears in the heading, before the ingredient list.
    for n, (text, _) in enumerate(labels):
        heading = text.split("ingredient")[0] if "ingredient" in text else ""
        for i in photo_items:
            if i not in owned and _contains(heading, _normalise(items[i].name)):
                owned[i] = [text]
                claimed.add(n)
                break
    # 2. Elimination: one label and one product left over belong together.
    free_labels = [n for n in range(len(labels)) if n not in claimed]
    free_items = [
        i for i in photo_items
        if i not in owned
        and not any(_contains(text, _normalise(items[i].name)) for text, _ in labels)
    ]
    if len(free_labels) == 1 and len(free_items) == 1:
        owned[free_items[0]] = [labels[free_labels[0]][0]]
        claimed.add(free_labels[0])

    return owned, [text for n, (text, _) in enumerate(labels) if n not in claimed]


def _upgrade(item: Item, hits: list[TermRule], note_prefix: str = "Safety check:") -> bool:
    """Apply the strictest hit. Never lowers a rating. Returns True if raised."""
    stricter = [h for h in hits if _RANK[h.severity] > _RANK[item.rating]]
    if not stricter:
        return False
    item.rating = max((h.severity for h in stricter), key=_RANK.__getitem__)
    item.safety_net_override = True
    notes = list(dict.fromkeys(h.note.strip() for h in stricter if h.note.strip()))
    if notes:
        reason = item.reason.strip()
        if reason and reason[-1] not in ".!?":
            reason += "."
        item.reason = f"{reason} {note_prefix} {' '.join(notes)}".strip()
    for h in stricter:
        if h.allergen_key not in item.matched_allergens:
            item.matched_allergens.append(h.allergen_key)
    return True


def _recipe_is_safe(recipe: Recipe, items: list[Item], rules: list[TermRule]) -> bool:
    safe = [_normalise(i.name) for i in items if i.rating == "safe"]
    unsafe = [_normalise(i.name) for i in items if i.rating != "safe"]

    def related(a: str, b: str) -> bool:  # "rice" <-> "basmati rice"
        return _contains(a, b) or _contains(b, a)

    for raw in recipe.uses:
        used = _normalise(raw)
        if not used:
            continue
        if used in unsafe:
            return False
        if used in safe or used in _STAPLES:
            continue
        if any(related(used, n) for n in unsafe):
            return False
        if not any(related(used, n) for n in safe):
            return False  # not one of the user's safe items

    # The title or steps must not sneak in an allergen or a flagged item.
    texts = [_normalise(t) for t in (recipe.title, *recipe.uses, *recipe.steps)]
    if _hits(texts, rules):
        return False
    for name in unsafe:
        if any(name == s or _contains(s, name) for s in safe):
            continue
        if any(_contains(t, name) for t in texts):
            return False
    return True


def apply_safety_net(
    result: CheckResponse,
    selected_allergen_keys: list[str],
    terms: list[TermRule],
) -> tuple[CheckResponse, int]:
    """Return (fixed copy of result, number of items whose rating was raised)."""
    result = result.model_copy(deep=True)
    selected = set(selected_allergen_keys)
    rules = [t for t in terms if t.allergen_key in selected and _normalise(t.term)]
    all_terms = [_normalise(t.term) for t in rules]

    owned, unclaimed = _attribute_labels(result.items, result.photo_readouts)
    overridden: set[int] = set()

    item_texts: list[list[str]] = []
    for i, item in enumerate(result.items):
        definite, hedged = _read_reason(item.reason, all_terms)
        texts = [_normalise(item.name), definite, *owned.get(i, [])]
        item_texts.append([*texts, hedged])
        doubts = [h.model_copy(update={"severity": "careful"}) for h in _hits([hedged], rules)]
        if _upgrade(item, _hits(texts, rules) + doubts):
            overridden.add(i)

    # A label we could not tie to one product mentions an allergen that no
    # flagged item accounts for: ask the user to be careful with photo items.
    for text in unclaimed:
        for hit in _hits([text], rules):
            covered = any(
                it.rating != "safe"
                and (
                    hit.allergen_key in it.matched_allergens
                    or any(h.allergen_key == hit.allergen_key for h in _hits(item_texts[i], rules))
                )
                for i, it in enumerate(result.items)
            )
            if covered:
                continue
            warning = TermRule(
                allergen_key=hit.allergen_key,
                term=hit.term,
                severity="careful",
                note=f"A label in your photos mentions {hit.term}. Check which food it is on.",
            )
            for i, it in enumerate(result.items):
                if it.source == "photo" and it.rating == "safe":
                    if _upgrade(it, [warning]):
                        overridden.add(i)

    result.recipes = [r for r in result.recipes if _recipe_is_safe(r, result.items, rules)]

    result.items.sort(key=lambda it: -_RANK[it.rating])  # stable: avoid, careful, safe
    result.summary = Summary(
        avoid=sum(it.rating == "avoid" for it in result.items),
        careful=sum(it.rating == "careful" for it in result.items),
        safe=sum(it.rating == "safe" for it in result.items),
    )
    return result, len(overridden)
