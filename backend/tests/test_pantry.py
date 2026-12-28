import pytest
from pydantic import ValidationError

from app.routers.pantry import AmountIn
from app.services.pantry import cooked_changes, group_catalog


def test_katalog_nach_kategorien():
    categories = [{"id": 1, "name": "Gemüse"}, {"id": 2, "name": "Obst"}, {"id": 3, "name": "Backwaren"}]
    ingredients = [
        {"id": 10, "name": "Zwiebel", "unit": "stk", "is_staple": False, "category_id": 1},
        {"id": 11, "name": "Aubergine", "unit": "stk", "is_staple": False, "category_id": 1},
        {"id": 20, "name": "Apfel", "unit": "stk", "is_staple": False, "category_id": 2},
    ]
    result = group_catalog(categories, ingredients, pantry={10: 3})
    assert [c["name"] for c in result] == ["Gemüse", "Obst"]        # leere Kategorie fällt weg
    assert [i["name"] for i in result[0]["items"]] == ["Aubergine", "Zwiebel"]
    assert {i["name"]: i["amount"] for i in result[0]["items"]} == {"Aubergine": 0, "Zwiebel": 3}


def test_menge_wird_geprueft():
    assert AmountIn(amount=0).amount == 0          # 0 = aus dem Vorrat entfernen
    assert AmountIn(amount=250).amount == 250
    with pytest.raises(ValidationError):
        AmountIn(amount=-5)
    with pytest.raises(ValidationError):
        AmountIn(amount=10**7)


def test_markierung_bald_verbrauchen_im_katalog():
    categories = [{"id": 1, "name": "Gemüse"}]
    ingredients = [
        {"id": 10, "name": "Spinat", "unit": "g", "is_staple": False, "category_id": 1},
        {"id": 11, "name": "Zwiebel", "unit": "stk", "is_staple": False, "category_id": 1},
    ]
    items = group_catalog(categories, ingredients, {10: 200, 11: 2}, use_soon={10})[0]["items"]
    assert {i["name"]: i["use_soon"] for i in items} == {"Spinat": True, "Zwiebel": False}


# ---------- "Vom Vorrat abziehen" nach dem Kochen ----------
def _ing(id, name, amount, unit="g", staple=False):
    return {"ingredient_id": id, "name": name, "unit": unit, "amount": amount, "is_staple": staple}


COOKED = {"base_servings": 2, "ingredients": [
    _ing(1, "Spinat", 300), _ing(2, "Feta", 100), _ing(3, "Ei", 2, unit="stk"), _ing(9, "Salz", 5, staple=True),
]}


def _changes(pantry, *, household=2, staples=True, use_soon=frozenset()):
    profile = {"household_size": household, "staples_always_available": staples}
    return {c["name"]: (c["before"], c["after"]) for c in cooked_changes(COOKED, profile, pantry, use_soon)}


def test_gekocht_zieht_bedarf_ab_und_wird_nie_negativ():
    # Spinat reicht, Feta nur teilweise (wird aufgebraucht), Ei ist nicht im Vorrat, 50 gehört nicht zum Rezept
    assert _changes({1: 500, 2: 60, 50: 100}) == {"Spinat": (500, 200), "Feta": (60, 0)}
    assert _changes({1: 300}) == {"Spinat": (300, 0)}
    assert _changes({}) == {}


def test_gekocht_rechnet_auf_haushaltsgroesse_um():
    assert _changes({1: 1000, 3: 4}, household=3) == {"Spinat": (1000, 550), "Ei": (4, 1)}


def test_gekocht_grundzutaten_nur_ohne_immer_da():
    assert _changes({9: 100}) == {}
    assert _changes({9: 100}, staples=False) == {"Salz": (100, 95)}


def test_gekocht_merkt_sich_markierung_fuer_rueckgaengig():
    profile = {"household_size": 2, "staples_always_available": True}
    changes = cooked_changes(COOKED, profile, {1: 500, 2: 500}, use_soon={1})
    assert {c["name"]: c["use_soon"] for c in changes} == {"Spinat": True, "Feta": False}
