import random

from app.services.filtering import within_cook_time
from app.services.scoring import similarity
from app.services.swipe import fits_profile, pick_cards, recipe_facts


def _recipe(id, *, diet="alles", halal=True, taste="herzhaft", minutes=30, ingredients=(), allergens=(), staples=()):
    return {
        "id": id, "title": f"Rezept {id}", "photo_url": None, "cook_minutes": minutes, "difficulty": "leicht",
        "diet_type": diet, "is_halal": halal, "taste": taste, "base_servings": 2,
        "ingredient_ids": set(ingredients), "all_ingredient_ids": set(ingredients) | set(staples),
        "allergen_ids": set(allergens),
    }


def _profile(**over):
    p = dict(diet="alles", max_cook_minutes=None, allergen_ids=set(), liked_ids=set(), disliked_ids=set(), tastes=set())
    p.update(over)
    return p


def test_recipe_facts_aus_datenbankzeile():
    row = {
        "id": 7, "title": "Pfannkuchen", "taste": "süß", "cook_minutes": 25,
        "recipe_ingredient": [
            {"ingredient_id": 1, "ingredient": {"is_staple": False, "ingredient_allergen": [{"allergen_id": 5}]}},
            {"ingredient_id": 2, "ingredient": {"is_staple": True, "ingredient_allergen": [{"allergen_id": 1}]}},
        ],
    }
    r = recipe_facts(row)
    assert r["ingredient_ids"] == {1}            # Grundzutat (Mehl) zählt nicht für Ähnlichkeit
    assert r["all_ingredient_ids"] == {1, 2}
    assert r["allergen_ids"] == {1, 5}           # Allergene auch aus Grundzutaten
    assert "recipe_ingredient" not in r


def test_kochzeit():
    assert within_cook_time(30, 30)
    assert not within_cook_time(35, 30)
    assert within_cook_time(90, None)            # 60+ min = keine Grenze


def test_nur_passende_rezepte():
    p = _profile(diet="vegetarisch", allergen_ids={3}, disliked_ids={9}, max_cook_minutes=30)
    assert fits_profile(_recipe(1, diet="vegan"), p)
    assert not fits_profile(_recipe(2, diet="alles"), p)                    # Fleisch
    assert not fits_profile(_recipe(3, diet="vegan", allergens={3}), p)     # Allergie
    assert not fits_profile(_recipe(4, diet="vegan", ingredients={9}), p)   # mag ich nicht
    assert not fits_profile(_recipe(5, diet="vegan", staples={9}), p)       # auch als Grundzutat nicht
    assert not fits_profile(_recipe(6, diet="vegan", minutes=45), p)        # zu lange


def test_halal():
    p = _profile(diet="halal")
    assert fits_profile(_recipe(1, halal=True), p)
    assert not fits_profile(_recipe(2, halal=False), p)


def test_karten_ohne_gewischte_und_unpassende():
    recipes = [_recipe(i) for i in range(1, 6)] + [_recipe(6, allergens={1})]
    cards = pick_cards(recipes, _profile(allergen_ids={1}), swipes={2: True, 3: False}, count=10, rng=random.Random(0))
    assert sorted(r["id"] for r in cards) == [1, 4, 5]


def test_hoechstens_count_karten():
    recipes = [_recipe(i) for i in range(1, 30)]
    assert len(pick_cards(recipes, _profile(), {}, count=10, rng=random.Random(1))) == 10


def test_lieblingszutaten_und_geschmack_zuerst():
    recipes = [
        _recipe(1, taste="süß", ingredients={50}),
        _recipe(2, taste="würzig", ingredients={10, 11}),   # zwei Lieblingszutaten
        _recipe(3, taste="frisch", ingredients={51}),
    ]
    p = _profile(liked_ids={10, 11}, tastes={"frisch", "würzig"})
    cards = pick_cards(recipes, p, {}, rng=random.Random(0))
    assert [r["id"] for r in cards] == [2, 3]   # süß nicht gewählt -> keine Karte


def test_ohne_gewaehlten_geschmack_alle_karten():
    recipes = [_recipe(1, taste="süß"), _recipe(2, taste="herzhaft")]
    cards = pick_cards(recipes, _profile(tastes=set()), {}, rng=random.Random(0))
    assert sorted(r["id"] for r in cards) == [1, 2]


def test_aehnlichkeit():
    a = _recipe(1, taste="würzig", minutes=30, ingredients={1, 2, 3})
    assert similarity(a, a) == 1.0
    b = _recipe(2, taste="süß", minutes=90, ingredients={7, 8})
    assert similarity(a, b) == 0.0
    c = _recipe(3, taste="würzig", minutes=30, ingredients={1, 2, 9})
    assert 0.5 < similarity(a, c) < 1.0


def test_aehnlich_zu_nicht_gemocht_kommt_spaeter():
    curry = _recipe(1, taste="würzig", ingredients={1, 2, 3})
    curry2 = _recipe(2, taste="würzig", ingredients={1, 2, 4})
    salat = _recipe(3, taste="frisch", minutes=10, ingredients={7, 8})
    cards = pick_cards([curry, curry2, salat], _profile(), swipes={1: False}, rng=random.Random(0))
    assert [r["id"] for r in cards] == [3, 2]
