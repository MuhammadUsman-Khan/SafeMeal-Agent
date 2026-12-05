"""Temporary seed data used only until A2 delivers app/seed_data.py.

Owned by A1. Once app/seed_data.py exists, db.py loads that instead and this file
is ignored. Same variable names as the frozen interface: ALLERGENS, TERMS, DEMO_RESULT.
"""

import json

from app.config import REPO_DIR

ALLERGENS = [
    {"key": "peanut", "label": "Peanuts", "icon": "nut", "sort_order": 1},
    {"key": "milk", "label": "Milk / Lactose", "icon": "milk", "sort_order": 2},
    {"key": "gluten", "label": "Gluten / Wheat", "icon": "wheat", "sort_order": 3},
    {"key": "soy", "label": "Soy", "icon": "bean", "sort_order": 4},
    {"key": "sesame", "label": "Sesame", "icon": "sprout", "sort_order": 5},
    {"key": "egg", "label": "Eggs", "icon": "egg", "sort_order": 6},
    {"key": "tree_nut", "label": "Tree nuts", "icon": "tree-deciduous", "sort_order": 7},
    {"key": "fish", "label": "Fish", "icon": "fish", "sort_order": 8},
    {"key": "shellfish", "label": "Shellfish", "icon": "shell", "sort_order": 9},
]

TERMS = [
    {"allergen_key": "peanut", "term": "peanut", "severity": "avoid", "note": "Contains peanut."},
    {"allergen_key": "peanut", "term": "groundnut", "severity": "avoid", "note": "Groundnut is another name for peanut."},
    {"allergen_key": "milk", "term": "milk", "severity": "avoid", "note": "Contains milk."},
    {"allergen_key": "milk", "term": "milk powder", "severity": "avoid", "note": "Milk powder is dried milk."},
    {"allergen_key": "milk", "term": "whey", "severity": "avoid", "note": "Whey is a protein from milk."},
    {"allergen_key": "milk", "term": "casein", "severity": "avoid", "note": "Casein is a protein from milk."},
    {"allergen_key": "milk", "term": "butter", "severity": "avoid", "note": "Butter is made from milk."},
    {"allergen_key": "milk", "term": "cheese", "severity": "avoid", "note": "Cheese is made from milk."},
    {"allergen_key": "soy", "term": "soy", "severity": "avoid", "note": "Contains soy."},
    {"allergen_key": "soy", "term": "lecithin", "severity": "careful", "note": "Lecithin is often made from soy."},
    {"allergen_key": "gluten", "term": "wheat", "severity": "avoid", "note": "Wheat contains gluten."},
    {"allergen_key": "gluten", "term": "semolina", "severity": "avoid", "note": "Semolina is made from wheat."},
    {"allergen_key": "gluten", "term": "couscous", "severity": "avoid", "note": "Couscous is made from wheat."},
    {"allergen_key": "sesame", "term": "tahini", "severity": "avoid", "note": "Tahini is made from sesame seeds."},
    {"allergen_key": "sesame", "term": "sesame", "severity": "avoid", "note": "Contains sesame."},
]

DEMO_RESULT = json.loads(
    (REPO_DIR / "shared" / "mock_check_response.json").read_text(encoding="utf-8")
)
