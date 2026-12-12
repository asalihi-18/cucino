from app.services.library import build_library


def _ing(id):
    return {"ingredient_id": id, "name": f"Zutat {id}", "unit": "g", "amount": 100, "is_staple": False}


def _recipe(id, title, *, diet="alles", halal=True, minutes=30, taste="herzhaft", allergens=(), ingredients=(1,)):
    return {
        "id": id, "title": title, "photo_url": None, "cook_minutes": minutes, "difficulty": "leicht",
        "diet_type": diet, "is_halal": halal, "taste": taste, "base_servings": 2,
        "ingredients": [_ing(i) for i in ingredients],
        "ingredient_ids": set(ingredients), "all_ingredient_ids": set(ingredients), "allergen_ids": set(allergens),
    }


def _profile(**over):
    return {**dict(diet="alles", household_size=2, max_cook_minutes=15, staples_always_available=True,
                   allergen_ids=set(), liked_ids=set(), disliked_ids=set(), tastes={"süß"}), **over}


def test_nur_allergene_und_ernaehrungsweise_fehlen():
    recipes = [
        _recipe(1, "Zucchini-Pasta", diet="vegetarisch", minutes=90, taste="würzig"),  # zu lange, anderer Geschmack
        _recipe(2, "Erdnuss-Curry", diet="vegan", allergens={4}),                        # Allergie
        _recipe(3, "Hähnchen-Reis", diet="alles"),                                       # nicht vegetarisch
        _recipe(4, "Apfelkuchen", diet="vegetarisch"),
    ]
    res = build_library(recipes, _profile(diet="vegetarisch", allergen_ids={4}), pantry={}, swipes={4: False},
                        ratings={1: "NEVER_AGAIN"})
    assert [r["title"] for r in res] == ["Apfelkuchen", "Zucchini-Pasta"]   # alphabetisch


def test_halal():
    recipes = [_recipe(1, "A", halal=True), _recipe(2, "B", halal=False)]
    assert [r["id"] for r in build_library(recipes, _profile(diet="halal"), pantry={}, swipes={})] == [1]


def test_gefaellt_mir_gekocht_und_mengenabgleich():
    recipes = [_recipe(1, "A", ingredients=(1, 2)), _recipe(2, "B"), _recipe(3, "C")]
    res = {r["id"]: r for r in build_library(recipes, _profile(), pantry={1: 500}, swipes={1: True, 2: False},
                                             selected_ids={3}, ratings={2: "TASTY"})}
    assert (res[1]["liked"], res[1]["cooked"], res[1]["rating"]) == (True, False, None)
    assert (res[2]["liked"], res[2]["cooked"], res[2]["rating"]) == (False, True, "TASTY")
    assert res[3]["selected"] and not res[1]["selected"]
    assert (res[1]["sufficient"], res[1]["total"], res[1]["missing_count"]) == (1, 2, 1)
    assert res[1]["diet_type"] == "alles" and res[1]["is_halal"]
