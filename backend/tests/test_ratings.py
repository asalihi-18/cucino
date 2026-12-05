import random

import pytest
from pydantic import ValidationError

from app.routers.ratings import RatingIn
from app.services.ratings import blocked_ids, ease, latest_ratings
from app.services.suggestions import build_suggestions
from app.services.swipe import pick_cards


def _ing(id):
    return {"ingredient_id": id, "name": f"Zutat {id}", "unit": "g", "amount": 100, "is_staple": False}


def _recipe(id, ingredients, *, taste="herzhaft", minutes=30, difficulty="leicht"):
    return {
        "id": id, "title": f"Rezept {id}", "photo_url": None, "cook_minutes": minutes, "difficulty": difficulty,
        "diet_type": "alles", "is_halal": True, "taste": taste, "base_servings": 2,
        "ingredients": [_ing(i) for i in ingredients],
        "ingredient_ids": set(ingredients), "all_ingredient_ids": set(ingredients), "allergen_ids": set(),
    }


def _profile():
    return dict(diet="alles", household_size=2, max_cook_minutes=None, staples_always_available=True,
                allergen_ids=set(), liked_ids=set(), disliked_ids=set(), tastes=set())


def _ids(res):
    return [r["id"] for r in res["recipes"]]


def test_neueste_bewertung_zaehlt():
    rows = [
        {"recipe_id": 1, "rating": "BORING", "cooked_at": "2026-12-01T18:00:00+00:00"},
        {"recipe_id": 1, "rating": "TASTY", "cooked_at": "2026-12-03T18:00:00+00:00"},
        {"recipe_id": 2, "rating": None, "cooked_at": None},           # nur ausgewählt, nicht bewertet
    ]
    assert latest_ratings(rows) == {1: "TASTY"}


def test_nicht_nochmal_und_sehr_aehnliche_fehlen():
    recipes = [
        _recipe(1, [1, 2, 3, 4]),
        _recipe(2, [1, 2, 3, 4, 5]),          # sehr ähnlich zu 1
        _recipe(3, [1, 2, 8, 9]),             # nur etwas ähnlich
        _recipe(4, [20, 21], taste="süß"),
    ]
    ratings = {1: "NEVER_AGAIN"}
    assert blocked_ids(recipes, ratings) == {1, 2}
    res = build_suggestions(recipes, _profile(), pantry={}, swipes={}, ratings=ratings)
    assert sorted(_ids(res)) == [3, 4]
    cards = pick_cards(recipes, _profile(), {}, rng=random.Random(0), blocked=blocked_ids(recipes, ratings))
    assert sorted(r["id"] for r in cards) == [3, 4]


def test_hat_geschmeckt_aehnliches_weiter_oben():
    recipes = [_recipe(1, [1, 2, 3]), _recipe(2, [10, 11, 12], taste="süß"), _recipe(3, [1, 2, 4])]
    res = build_suggestions(recipes, _profile(), pantry={}, swipes={}, ratings={1: "TASTY"})
    assert _ids(res)[:2] == [1, 3]


def test_zu_langweilig_aehnliches_weiter_unten():
    recipes = [_recipe(1, [1, 2, 3]), _recipe(2, [1, 2, 4]), _recipe(3, [10, 11, 12], taste="süß")]
    res = build_suggestions(recipes, _profile(), pantry={}, swipes={}, ratings={1: "BORING"})
    assert _ids(res)[0] == 3


def test_zu_aufwendig_einfachere_zuerst():
    recipes = [
        _recipe(1, [1, 2], minutes=60, difficulty="schwer"),
        _recipe(2, [3, 4], minutes=45, difficulty="mittel"),
        _recipe(3, [5, 6], minutes=15, difficulty="leicht"),
    ]
    res = build_suggestions(recipes, _profile(), pantry={}, swipes={}, ratings={1: "TOO_COMPLEX"})
    assert _ids(res) == [3, 2, 1]
    assert ease(recipes[2]) > ease(recipes[1]) > ease(recipes[0]) == 0


def test_bewertung_wird_geprueft():
    assert RatingIn(recipe_id=1, rating="TASTY").rating == "TASTY"
    with pytest.raises(ValidationError):
        RatingIn(recipe_id=1, rating="SUPER")
