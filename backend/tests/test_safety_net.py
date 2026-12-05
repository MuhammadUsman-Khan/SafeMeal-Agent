"""Safety net unit tests. No network."""

import pytest

from app.schemas import CheckResponse, Item, PhotoReadout, Recipe, TermRule
from app.seed_data import ALLERGENS, DEMO_RESULT, TERMS
from app.services.safety_net import apply_safety_net

RULES = [TermRule(**t) for t in TERMS]
ALL_KEYS = [a["key"] for a in ALLERGENS]


def item(name, rating="safe", reason="None of your listed allergens.", source="typed"):
    return Item(name=name, rating=rating, reason=reason, source=source)


def recipe(*uses, steps=("Cook and serve.",), title="Bowl"):
    return Recipe(title=title, uses=list(uses), time_minutes=10, steps=list(steps))


def run(items, keys, recipes=(), readouts=()):
    result = CheckResponse(items=list(items), recipes=list(recipes), photo_readouts=list(readouts))
    return apply_safety_net(result, keys, RULES)


def ratings(result):
    return {i.name: i.rating for i in result.items}


# ---- Knowledge base --------------------------------------------------------


def test_seed_data_is_complete_and_valid():
    assert len(ALLERGENS) == 9
    assert len(TERMS) >= 60
    assert all(t["note"] and t["allergen_key"] in ALL_KEYS for t in TERMS)
    pairs = [(t["allergen_key"], t["term"]) for t in TERMS]
    assert len(pairs) == len(set(pairs))


def test_demo_result_is_valid_and_consistent_with_the_safety_net():
    demo = CheckResponse.model_validate(DEMO_RESULT)
    fixed, overrides = apply_safety_net(demo, ["peanut", "milk"], RULES)
    assert overrides == 0
    assert fixed.summary.model_dump() == {"avoid": 2, "careful": 1, "safe": 4}
    assert len(fixed.recipes) == 2
    assert sum(i.safety_net_override for i in fixed.items) == 1


# ---- Matching --------------------------------------------------------------


@pytest.mark.parametrize(
    "name,key,expected",
    [
        ("Whey powder", "milk", "avoid"),
        ("Casein", "milk", "avoid"),
        ("Sunflower lecithin", "soy", "careful"),
        ("Tahini", "sesame", "avoid"),
        ("Semolina", "gluten", "avoid"),
        ("Roasted PEANUTS!", "peanut", "avoid"),
        ("Anchovies", "fish", "avoid"),
        ("Almonds", "tree_nut", "avoid"),
        ("Eggs", "egg", "avoid"),
        ("Rolled oats", "gluten", "careful"),
        ("Soy sauce", "gluten", "avoid"),
        ("Peanut oil", "peanut", "avoid"),
        ("Fish sauce", "fish", "avoid"),
        ("Za'atar", "sesame", "careful"),
        ("Condensed milk", "milk", "avoid"),
    ],
)
def test_term_upgrades_a_safe_item(name, key, expected):
    result, overrides = run([item(name)], [key])
    got = result.items[0]
    assert got.rating == expected
    assert got.safety_net_override and overrides == 1
    assert got.matched_allergens == [key]
    assert "Safety check:" in got.reason


@pytest.mark.parametrize(
    "name,key",
    [
        ("Dryer sheet", "gluten"),  # "rye" must not match inside a word
        ("Eggplant", "egg"),
        ("Buckwheat", "gluten"),
        ("Coconut milk", "milk"),
        ("Peanut butter", "milk"),
        ("Butter beans", "milk"),
        ("Rice flour", "gluten"),
    ],
)
def test_no_false_positive(name, key):
    result, overrides = run([item(name)], [key])
    assert result.items[0].rating == "safe"
    assert overrides == 0


def test_masked_phrase_does_not_hide_a_second_real_match():
    result, _ = run([item("Coconut milk with whey")], ["milk"])
    assert result.items[0].rating == "avoid"


def test_negated_mention_in_reason_is_ignored():
    reason = "A plain grain. It has no wheat or gluten and is gluten-free."
    result, overrides = run([item("Rice", reason=reason)], ["gluten"])
    assert result.items[0].rating == "safe" and overrides == 0


def test_positive_mention_in_reason_still_counts():
    reason = "No peanuts, but the label lists whey."
    result, _ = run([item("Snack bar", reason=reason)], ["milk", "peanut"])
    assert result.items[0].rating == "avoid"
    assert result.items[0].matched_allergens == ["milk"]


@pytest.mark.parametrize(
    "reason",
    [
        "The label should be checked to make sure it is not made from peanut oil.",
        "Some cooking oils include peanut oil.",
        "The source is not specified and could be made from peanut oil.",
    ],
)
def test_a_guess_in_the_reason_means_careful_not_avoid(reason):
    result, _ = run([item("Cooking oil", reason=reason)], ["peanut"])
    assert result.items[0].rating == "careful"


def test_a_hedged_reason_does_not_soften_the_name():
    result, _ = run([item("Peanut oil", reason="Could be a problem.")], ["peanut"])
    assert result.items[0].rating == "avoid"


def test_item_name_is_never_treated_as_negated():
    result, _ = run([item("No milk cookies")], ["milk"])
    assert result.items[0].rating == "avoid"


# ---- Rating rules ----------------------------------------------------------


def test_never_downgrades():
    result, overrides = run([item("Lecithin", rating="avoid", reason="Could be soy.")], ["soy"])
    assert result.items[0].rating == "avoid"
    assert not result.items[0].safety_net_override and overrides == 0


def test_unmatched_avoid_is_left_alone():
    result, _ = run([item("Rice", rating="avoid")], ["milk"])
    assert result.items[0].rating == "avoid"


def test_no_selected_allergens_changes_nothing():
    original = CheckResponse(
        items=[item("Milk"), item("Peanut butter")],
        recipes=[recipe("Milk", "Peanut butter")],
    )
    fixed, overrides = apply_safety_net(original, [], RULES)
    assert overrides == 0
    assert [i.model_dump() for i in fixed.items] == [i.model_dump() for i in original.items]
    assert len(fixed.recipes) == 1


def test_input_is_not_mutated():
    original = CheckResponse(items=[item("Whey")])
    apply_safety_net(original, ["milk"], RULES)
    assert original.items[0].rating == "safe"


def test_summary_recomputed_and_sorted_stably():
    result, overrides = run(
        [item("Rice"), item("Lecithin"), item("Whey"), item("Lentils"), item("Butter")],
        ["milk", "soy"],
    )
    assert [i.name for i in result.items] == ["Whey", "Butter", "Lecithin", "Rice", "Lentils"]
    assert result.summary.model_dump() == {"avoid": 2, "careful": 1, "safe": 2}
    assert overrides == 3


# ---- Photo labels ----------------------------------------------------------


def test_single_label_is_applied_to_the_single_photo_product():
    result, _ = run(
        [item("Biscuits", source="photo")],
        ["milk"],
        readouts=[PhotoReadout(photo_index=1, readable=True, detected_text="Ingredients: sugar, whey.")],
    )
    assert result.items[0].rating == "avoid"


def test_two_labels_go_to_the_right_products():
    result, _ = run(
        [item("Peanut butter", "avoid", source="photo"), item("Biscuits", source="photo"),
         item("Soy lecithin", "careful", source="photo")],
        ["peanut", "milk"],
        readouts=[
            PhotoReadout(photo_index=1, readable=True,
                         detected_text="Peanut butter. Ingredients: roasted peanuts, salt."),
            PhotoReadout(photo_index=2, readable=True,
                         detected_text="Ingredients: wheat flour, milk powder, soy lecithin."),
        ],
    )
    assert ratings(result) == {"Peanut butter": "avoid", "Biscuits": "avoid", "Soy lecithin": "careful"}


def test_unclaimed_label_allergen_makes_photo_items_careful():
    result, _ = run(
        [item("Snack A", source="photo"), item("Snack B", source="photo"), item("Rice")],
        ["milk"],
        readouts=[PhotoReadout(photo_index=1, readable=True, detected_text="Ingredients: casein.")],
    )
    assert ratings(result) == {"Snack A": "careful", "Snack B": "careful", "Rice": "safe"}


# ---- Recipes ---------------------------------------------------------------


def test_recipes_using_upgraded_items_are_removed():
    result, _ = run(
        [item("Bread"), item("Cheese"), item("Rice"), item("Lentils")],
        ["milk", "gluten"],
        recipes=[recipe("Bread", "Cheese"), recipe("Rice", "Lentils", "water", "salt")],
    )
    assert [r.uses for r in result.recipes] == [["Rice", "Lentils", "water", "salt"]]


@pytest.mark.parametrize(
    "bad",
    [
        recipe("rice"),  # partial match against the non-safe "Basmati rice"
        recipe("Lentils", "Honey"),  # not one of the user's items
        recipe("Lentils", steps=["Stir in a knob of butter."]),  # allergen in the steps
        recipe("Lentils", steps=["Serve with the basmati rice."]),  # flagged item in the steps
    ],
)
def test_unsafe_recipes_are_removed(bad):
    result, _ = run(
        [item("Basmati rice", rating="careful"), item("Lentils")], ["milk"], recipes=[bad]
    )
    assert result.recipes == []


def test_exact_safe_item_is_not_blocked_by_a_longer_flagged_name():
    result, _ = run(
        [item("Rice"), item("Rice pudding", rating="avoid")], ["milk"], recipes=[recipe("Rice")]
    )
    assert len(result.recipes) == 1
