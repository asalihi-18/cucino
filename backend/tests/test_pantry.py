import pytest
from pydantic import ValidationError

from app.routers.pantry import AmountIn
from app.services.pantry import group_catalog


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
