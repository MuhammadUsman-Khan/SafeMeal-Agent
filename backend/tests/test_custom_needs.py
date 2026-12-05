from app.schemas import CheckResponse, Item, Recipe
from app.seed_data import TERMS
from app.schemas import TermRule
from app.services.custom_needs import build_rules, flag_possible_matches, parse_keywords
from app.services.safety_net import apply_safety_net


def check(custom: str, *names: str, recipes=()):
    result = CheckResponse(
        items=[Item(name=n, rating="safe", reason="None of your listed allergens.") for n in names],
        recipes=list(recipes),
    )
    keys, literal = build_rules(parse_keywords(custom))
    rules = [TermRule(**t) for t in TERMS if t["allergen_key"] in keys] + literal
    flag_possible_matches(result.items, literal)
    fixed, _ = apply_safety_net(result, keys + [r.allergen_key for r in literal], rules)
    return fixed, {i.name: i.rating for i in fixed.items}


def test_keywords_are_split_and_cleaned():
    assert parse_keywords("White Rice, mango allergy; allergic to Kiwi and corn, mango") == [
        "white rice", "mango", "kiwi", "corn",
    ]


def test_typed_allergy_inside_a_longer_ingredient():
    _, ratings = check("white rice", "cooked white rice", "brown rice")
    assert ratings == {"cooked white rice": "avoid", "brown rice": "safe"}


def test_every_comma_separated_allergy_is_applied():
    _, ratings = check("white rice, mangoes, kiwi", "white rice", "mango juice", "kiwis", "apple")
    assert ratings == {"white rice": "avoid", "mango juice": "avoid", "kiwis": "avoid", "apple": "safe"}


def test_generic_name_is_careful():
    _, ratings = check("white rice", "rice", "cooked rice", "rice flour")
    assert ratings == {"rice": "careful", "cooked rice": "careful", "rice flour": "safe"}


def test_typed_alias_uses_the_builtin_terms():
    _, ratings = check("dairy", "whey powder", "coconut milk")
    assert ratings == {"whey powder": "avoid", "coconut milk": "safe"}


def test_recipes_drop_typed_allergens():
    recipe = Recipe(title="Bowl", uses=["cooked white rice"], time_minutes=5, steps=["Serve."])
    result, _ = check("white rice", "cooked white rice", recipes=[recipe])
    assert result.recipes == []


def test_health_conditions_are_left_to_the_ai():
    assert build_rules(parse_keywords("diabetic, vegan")) == ([], [])
