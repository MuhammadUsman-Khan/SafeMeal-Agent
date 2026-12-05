"""Turns the user's own allergy keywords into safety-net rules.

Without this, anything typed by hand would rely on the AI alone. Pure and I/O free.
"""

import re

from app.schemas import Item, TermRule

MAX_KEYWORDS = 15

# Typed words that mean one of the built-in allergens: use its full term list.
ALIASES: dict[str, tuple[str, ...]] = {
    "milk": ("milk",), "dairy": ("milk",), "lactose": ("milk",),
    "peanut": ("peanut",), "groundnut": ("peanut",),
    "gluten": ("gluten",),
    "soy": ("soy",), "soya": ("soy",),
    "sesame": ("sesame",),
    "egg": ("egg",),
    "tree nut": ("tree_nut",), "nut": ("tree_nut", "peanut"),
    "fish": ("fish",),
    "shellfish": ("shellfish",), "seafood": ("fish", "shellfish"),
}

# Health needs, not food names: only the AI can judge these.
CONDITIONS = {
    "diabetic", "diabetes", "vegetarian", "vegan", "halal", "kosher", "pregnant",
    "pregnancy", "high blood pressure", "hypertension", "low salt", "low sodium",
    "low sugar", "low fat", "heart disease", "kidney disease", "celiac", "coeliac",
}

# Words that describe how a food is prepared, not which food it is.
_DESCRIPTORS = {
    "cooked", "raw", "boiled", "steamed", "fried", "dried", "dry", "plain",
    "canned", "tinned", "fresh", "frozen", "cooking", "leftover",
}

_PREFIX = re.compile(r"^(?:i am |i m |im )?(?:allergic to |allergy to |intolerant to |avoid |no )")
_SUFFIX = re.compile(r" (?:allergy|allergies|allergic|intolerance|intolerant|free)$")


def _clean(text: str) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", text.lower()).split())


def _singular(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("oes"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us")):
        return word[:-1]
    return word


def parse_keywords(text: str | None) -> list[str]:
    """Split "white rice, Mango allergy; allergic to kiwi" into clean keywords."""
    out: list[str] = []
    for part in re.split(r"[,;\n،]|\band\b|&", text or "", flags=re.IGNORECASE):
        word = _SUFFIX.sub("", _PREFIX.sub("", _clean(part))).strip()
        if len(word) > 1 and word not in out:
            out.append(word)
    return out[:MAX_KEYWORDS]


def build_rules(keywords: list[str]) -> tuple[list[str], list[TermRule]]:
    """Return (built-in allergen keys to switch on, literal rules for everything else)."""
    keys: list[str] = []
    rules: list[TermRule] = []
    for word in keywords:
        if word in CONDITIONS:
            continue
        single = _singular(word)
        known = ALIASES.get(word) or ALIASES.get(single)
        if known:
            keys += [k for k in known if k not in keys]
            continue
        rules += [
            TermRule(
                allergen_key=word, term=term, severity="avoid",
                note=f"Contains {word}, which you asked to avoid.",
            )
            for term in dict.fromkeys((word, single))
        ]
    return keys, rules


def flag_possible_matches(items: list[Item], rules: list[TermRule]) -> int:
    """A plain "rice" could be the "white rice" the user avoids: mark it careful."""
    raised = 0
    for item in items:
        if item.rating != "safe":
            continue
        words = [_singular(w) for w in _clean(item.name).split() if w not in _DESCRIPTORS]
        for rule in rules:
            parts = [_singular(w) for w in rule.term.split()]
            if len(parts) > 1 and words == parts[-1:]:
                item.rating = "careful"
                item.safety_net_override = True
                item.reason = (
                    f"{item.reason} Safety check: This might be {rule.allergen_key}, "
                    "which you asked to avoid. Check which kind it is."
                ).strip()
                item.matched_allergens.append(rule.allergen_key)
                raised += 1
                break
    return raised
