import re
from pathlib import Path

from app.services.goals import (
    EXPENSIVE, PROTEIN, SIDES, VEGETABLES_AND_FRUIT, balance, cheapness, goal_bonus, goal_labels,
)
from app.services.suggestions import build_suggestions


def _recipe(id, *names, taste="herzhaft"):
    ingredients = [{"ingredient_id": sum(map(ord, n)), "name": n, "unit": "g", "amount": 100, "is_staple": False} for n in names]
    ids = {i["ingredient_id"] for i in ingredients}
    return {"id": id, "title": f"Rezept {id}", "photo_url": None, "cook_minutes": 30, "difficulty": "leicht",
            "diet_type": "vegan", "is_halal": True, "taste": taste, "base_servings": 2, "ingredients": ingredients,
            "ingredient_ids": ids, "all_ingredient_ids": ids, "allergen_ids": set()}


def test_alle_namen_stehen_im_katalog():
    # Ein Tippfehler in den Listen würde sonst unbemerkt bleiben
    seed = (Path(__file__).parents[2] / "database" / "02_seed_katalog.sql").read_text(encoding="utf-8")
    catalog = set(re.findall(r"'([^']+)'", seed))
    assert (EXPENSIVE | VEGETABLES_AND_FRUIT | PROTEIN | SIDES) - catalog == set()


def test_guenstig_ohne_teure_zutaten():
    assert cheapness(_recipe(1, "Rote Linsen", "Reis")) == 1
    assert cheapness(_recipe(2, "Lachsfilet", "Reis")) == 0.5
    assert cheapness(_recipe(3, "Lachsfilet", "Parmesan", "Walnüsse")) == 0


def test_ausgewogen_braucht_gemuese_eiweiss_und_beilage():
    assert balance(_recipe(1, "Paprika", "Karotten", "Kichererbsen", "Reis")) == 1
    assert balance(_recipe(2, "Paprika", "Zwiebel", "Knoblauch", "Reis")) == 0.5     # Zwiebel zählt nicht als Portion
    assert balance(_recipe(3, "Sahne")) == 0


def test_ohne_ziel_keine_wirkung():
    r = _recipe(1, "Paprika", "Karotten", "Kichererbsen", "Reis")
    assert goal_bonus(r, set()) == 0 and goal_labels(r, set()) == []
    assert goal_bonus(r, {"weniger wegwerfen"}) == 0
    assert goal_labels(r, {"günstiger", "ausgewogen"}) == ["Günstig", "Ausgewogen"]


def _order(goals, pantry=None):
    profile = dict(diet="alles", household_size=2, max_cook_minutes=None, staples_always_available=True,
                   allergen_ids=set(), liked_ids=set(), disliked_ids=set(), tastes=set(), goals=goals)
    recipes = [
        _recipe(1, "Lachsfilet", "Sahne"),
        _recipe(2, "Penne", "Sahne"),
        _recipe(3, "Hähnchenbrust", "Brokkoli", "Karotten", "Reis"),
    ]
    result = build_suggestions(recipes, profile, pantry or {}, swipes={})
    return [r["id"] for r in result["recipes"]]


def test_ziele_aendern_die_reihenfolge():
    assert _order(set()) == [1, 2, 3]
    assert _order({"günstiger"})[0] == 2
    assert _order({"ausgewogen"})[0] == 3


def test_wenig_fehlendes_zaehlt_weiter_mehr_als_ziele():
    salmon, cream = sum(map(ord, "Lachsfilet")), sum(map(ord, "Sahne"))
    assert _order({"günstiger"}, {salmon: 500, cream: 500})[0] == 1   # sofort kochbar bleibt oben
