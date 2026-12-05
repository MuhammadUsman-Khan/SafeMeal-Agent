"""Allergen knowledge base and demo result. Owned by A2.

db.py validates DEMO_RESULT and rebuilds the knowledge tables from this file on
every start. Terms are lowercase; the safety net also matches simple plurals, so
only singular forms are listed.
"""

ALLERGENS: list[dict] = [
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


def _terms(allergen_key: str, severity: str, entries: dict[str, str]) -> list[dict]:
    return [
        {"allergen_key": allergen_key, "term": term, "severity": severity, "note": note}
        for term, note in entries.items()
    ]


TERMS: list[dict] = [
    # ---- Peanut ------------------------------------------------------------
    *_terms("peanut", "avoid", {
        "peanut": "This contains peanut.",
        "groundnut": "Groundnut is another name for peanut.",
        "ground nut": "Ground nut is another name for peanut.",
        "monkey nut": "Monkey nut is another name for peanut.",
        "peanut butter": "Peanut butter is made from peanuts.",
        "peanut oil": "Peanut oil is pressed from peanuts.",
        "arachis oil": "Arachis oil is another name for peanut oil.",
        "satay": "Satay sauce is usually made with peanuts.",
    }),
    *_terms("peanut", "careful", {
        "mixed nuts": "Mixed nuts often include peanuts.",
        "praline": "Praline can contain peanuts.",
    }),
    # ---- Milk --------------------------------------------------------------
    *_terms("milk", "avoid", {
        "milk": "This contains milk.",
        "dairy": "Dairy means food made from milk.",
        "milk powder": "Milk powder is dried milk.",
        "skimmed milk": "Skimmed milk is milk with the fat removed.",
        "milk solids": "Milk solids are the dried parts of milk.",
        "condensed milk": "Condensed milk is thick, sweet milk.",
        "evaporated milk": "Evaporated milk is milk with some water removed.",
        "milk chocolate": "Milk chocolate is made with milk.",
        "whey": "Whey is a protein from milk.",
        "casein": "Casein is a protein from milk.",
        "caseinate": "Caseinate is made from a milk protein.",
        "sodium caseinate": "Sodium caseinate is made from a milk protein.",
        "lactose": "Lactose is the sugar in milk.",
        "butter": "Butter is made from milk.",
        "buttermilk": "Buttermilk is a milk product.",
        "ghee": "Ghee is clarified butter, made from milk.",
        "cream": "Cream is the fatty part of milk.",
        "cheese": "Cheese is made from milk.",
        "yogurt": "Yogurt is made from milk.",
        "yoghurt": "Yoghurt is made from milk.",
        "curd": "Curd is made from milk.",
        "paneer": "Paneer is a fresh cheese made from milk.",
        "khoya": "Khoya is thickened, dried milk.",
    }),
    *_terms("milk", "careful", {
        "custard powder": "Custard is often made with milk. Check the label.",
        "custard": "Custard is usually made with milk.",
        "chocolate": "Chocolate often contains milk. Check the label.",
        "margarine": "Some margarine contains milk. Check the label.",
        "pesto": "Pesto usually contains cheese.",
    }),
    # ---- Gluten ------------------------------------------------------------
    *_terms("gluten", "avoid", {
        "gluten": "This contains gluten.",
        "wheat": "Wheat contains gluten.",
        "flour": "Flour is usually made from wheat.",
        "atta": "Atta is wheat flour.",
        "maida": "Maida is refined wheat flour.",
        "semolina": "Semolina is made from wheat.",
        "couscous": "Couscous is made from wheat.",
        "bulgur": "Bulgur is cracked wheat.",
        "barley": "Barley contains gluten.",
        "rye": "Rye contains gluten.",
        "spelt": "Spelt is a type of wheat.",
        "malt": "Malt is usually made from barley.",
        "seitan": "Seitan is made from wheat gluten.",
        "pasta": "Pasta is usually made from wheat.",
        "spaghetti": "Spaghetti is usually made from wheat.",
        "macaroni": "Macaroni is usually made from wheat.",
        "vermicelli": "Vermicelli is often made from wheat.",
        "bread": "Bread is usually made from wheat.",
        "breadcrumbs": "Breadcrumbs are made from bread.",
        "instant noodles": "Instant noodles are usually made from wheat.",
        "soy sauce": "Soy sauce is usually made with wheat.",
    }),
    *_terms("gluten", "careful", {
        "oat": "Oats are often mixed with wheat.",
        "oats": "Oats are often mixed with wheat.",
        "noodles": "Many noodles are made from wheat.",
        "biscuit": "Biscuits are usually made from wheat.",
        "cracker": "Crackers are usually made from wheat.",
        "custard powder": "Custard powder may contain wheat. Check the label.",
        "stock cube": "Stock cubes can contain wheat. Check the label.",
    }),
    # ---- Soy ---------------------------------------------------------------
    *_terms("soy", "avoid", {
        "soy": "This contains soy.",
        "soya": "Soya is another spelling of soy.",
        "soybean": "Soybeans are soy.",
        "soyabean": "Soya beans are soy.",
        "tofu": "Tofu is made from soybeans.",
        "edamame": "Edamame are young soybeans.",
        "soy sauce": "Soy sauce is made from soybeans.",
        "miso": "Miso is usually made from soybeans.",
        "tempeh": "Tempeh is made from soybeans.",
    }),
    *_terms("soy", "careful", {
        "lecithin": "Lecithin is often made from soy.",
        "vegetable protein": "Vegetable protein is often made from soy.",
    }),
    # ---- Sesame ------------------------------------------------------------
    *_terms("sesame", "avoid", {
        "sesame": "This contains sesame.",
        "sesame oil": "Sesame oil is pressed from sesame seeds.",
        "tahini": "Tahini is made from sesame seeds.",
        "hummus": "Hummus usually contains tahini, made from sesame.",
        "houmous": "Houmous usually contains tahini, made from sesame.",
        "halva": "Halva is often made from sesame seeds.",
        "gingelly": "Gingelly is another name for sesame.",
        "benne": "Benne is another name for sesame.",
    }),
    *_terms("sesame", "careful", {
        "zaatar": "Zaatar spice mix usually contains sesame.",
    }),
    # ---- Egg ---------------------------------------------------------------
    *_terms("egg", "avoid", {
        "egg": "This contains egg.",
        "albumin": "Albumin is a protein from egg white.",
        "albumen": "Albumen is egg white.",
        "mayonnaise": "Mayonnaise is made with egg.",
        "mayo": "Mayo is made with egg.",
        "meringue": "Meringue is made from egg whites.",
    }),
    *_terms("egg", "careful", {
        "custard": "Custard is often made with egg.",
    }),
    # ---- Tree nuts ---------------------------------------------------------
    *_terms("tree_nut", "avoid", {
        "tree nut": "This contains tree nuts.",
        "almond": "Almond is a tree nut.",
        "cashew": "Cashew is a tree nut.",
        "walnut": "Walnut is a tree nut.",
        "pistachio": "Pistachio is a tree nut.",
        "hazelnut": "Hazelnut is a tree nut.",
        "pecan": "Pecan is a tree nut.",
        "macadamia": "Macadamia is a tree nut.",
        "brazil nut": "Brazil nut is a tree nut.",
        "marzipan": "Marzipan is made from almonds.",
    }),
    *_terms("tree_nut", "careful", {
        "mixed nuts": "Mixed nuts usually include tree nuts.",
        "praline": "Praline is usually made with nuts.",
        "nougat": "Nougat often contains nuts.",
        "pesto": "Pesto often contains nuts.",
    }),
    # ---- Fish --------------------------------------------------------------
    *_terms("fish", "avoid", {
        "fish": "This contains fish.",
        "tuna": "Tuna is a fish.",
        "sardine": "Sardine is a fish.",
        "anchovy": "Anchovy is a fish.",
        "salmon": "Salmon is a fish.",
        "mackerel": "Mackerel is a fish.",
        "cod": "Cod is a fish.",
        "fish sauce": "Fish sauce is made from fish.",
        "worcestershire": "Worcestershire sauce usually contains fish.",
        "surimi": "Surimi is made from fish.",
    }),
    # ---- Shellfish ---------------------------------------------------------
    *_terms("shellfish", "avoid", {
        "shellfish": "This contains shellfish.",
        "shrimp": "Shrimp is a shellfish.",
        "prawn": "Prawn is a shellfish.",
        "crab": "Crab is a shellfish.",
        "lobster": "Lobster is a shellfish.",
        "crayfish": "Crayfish is a shellfish.",
        "oyster sauce": "Oyster sauce is made from oysters, a shellfish.",
        "mussel": "Mussel is a shellfish.",
    }),
]


# Hand-written result for the demo story: Amna avoids peanuts and lactose.
DEMO_RESULT: dict = {
    "summary": {"avoid": 2, "careful": 1, "safe": 4},
    "items": [
        {
            "name": "Peanut butter",
            "rating": "avoid",
            "reason": "Made from peanuts, which you listed as an allergy.",
            "explanation": "A thick spread made from ground roasted peanuts.",
            "matched_allergens": ["peanut"],
            "source": "photo",
            "safety_net_override": False,
        },
        {
            "name": "Biscuits",
            "rating": "avoid",
            "reason": "The label lists milk powder, which can upset lactose intolerance. "
                      "Safety check: Milk powder is dried milk.",
            "explanation": "Sweet baked snacks made from flour, sugar and fat.",
            "matched_allergens": ["milk"],
            "source": "photo",
            "safety_net_override": True,
        },
        {
            "name": "Soy lecithin",
            "rating": "careful",
            "reason": "Lecithin is often made from soy and is mixed into many packaged foods. "
                      "Check the package if soy affects you.",
            "explanation": "An additive that helps ingredients mix smoothly.",
            "matched_allergens": [],
            "source": "photo",
            "safety_net_override": False,
        },
        {
            "name": "Rice",
            "rating": "safe",
            "reason": "A plain grain with none of your listed allergens.",
            "explanation": "A staple grain that is boiled or steamed.",
            "matched_allergens": [],
            "source": "typed",
            "safety_net_override": False,
        },
        {
            "name": "Lentils",
            "rating": "safe",
            "reason": "A plain legume with none of your listed allergens.",
            "explanation": "Small dried seeds that cook soft and are high in protein.",
            "matched_allergens": [],
            "source": "typed",
            "safety_net_override": False,
        },
        {
            "name": "Canned tuna",
            "rating": "safe",
            "reason": "None of your listed allergens. Check the can for added ingredients.",
            "explanation": "Cooked tuna preserved in a can with water or oil.",
            "matched_allergens": [],
            "source": "typed",
            "safety_net_override": False,
        },
        {
            "name": "Cooking oil",
            "rating": "safe",
            "reason": "A plain oil. Check the label for added ingredients.",
            "explanation": "Vegetable oil used for frying and cooking.",
            "matched_allergens": [],
            "source": "typed",
            "safety_net_override": False,
        },
    ],
    "photo_readouts": [
        {
            "photo_index": 1,
            "readable": True,
            "detected_text": "Peanut butter. Ingredients: roasted peanuts, salt.",
        },
        {
            "photo_index": 2,
            "readable": True,
            "detected_text": "Ingredients: wheat flour, sugar, vegetable oil, milk powder, "
                             "soy lecithin, salt.",
        },
    ],
    "needs_typed_input": False,
    "needs_typed_input_message": None,
    "recipes": [
        {
            "title": "Lentil & Rice Bowl",
            "uses": ["Rice", "Lentils", "Cooking oil"],
            "time_minutes": 30,
            "steps": [
                "Rinse 1 cup of lentils and 1 cup of rice.",
                "Boil the lentils in 3 cups of water for 15 minutes.",
                "Add the rice and 1 more cup of water. Cook for 15 minutes until soft.",
                "Heat 1 spoon of oil and pour it over the bowl.",
                "Add salt and pepper to taste and serve warm.",
            ],
        },
        {
            "title": "Tuna Rice",
            "uses": ["Rice", "Canned tuna", "Cooking oil"],
            "time_minutes": 20,
            "steps": [
                "Cook 1 cup of rice in 2 cups of water for 15 minutes.",
                "Drain the canned tuna.",
                "Heat 1 spoon of oil in a pan and warm the tuna for 2 minutes.",
                "Mix the tuna into the rice.",
                "Add salt and pepper and serve.",
            ],
        },
    ],
    "general_note": "Always check the package label for allergen and cross-contamination "
                    "warnings. SafeMeal gives guidance, not medical advice.",
    "latency_ms": 0,
}
