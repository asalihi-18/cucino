import pytest
from pydantic import ValidationError

from app.schemas.profile import ProfileAnswers
from app.services.profile import answers_from_row, group_ids, pref_rows


def test_gueltige_antworten():
    a = ProfileAnswers(
        diet="vegetarisch", household_size=3, max_cook_minutes=30,
        allergens=["Nüsse", "Nüsse"], likes=["Pasta"], dislikes=["Pilze"],
        tastes=["herzhaft"], goals=["weniger wegwerfen"],
    )
    assert a.allergens == ["Nüsse"]  # doppelte werden entfernt
    assert a.max_cook_minutes == 30


@pytest.mark.parametrize("bad", [
    {"diet": "paleo"},
    {"tastes": ["bitter"]},
    {"goals": ["schneller"]},
    {"household_size": 0},
    {"max_cook_minutes": 0},
    {"likes": ["Pasta"], "dislikes": ["Pasta"]},
])
def test_ungueltige_antworten(bad):
    with pytest.raises(ValidationError):
        ProfileAnswers(**bad)


def test_60_plus_heisst_keine_grenze():
    assert ProfileAnswers().max_cook_minutes is None


def test_gruppen_werden_zu_zutaten():
    groups = group_ids([
        {"id": 1, "group_name": "Pasta"}, {"id": 2, "group_name": "Pasta"},
        {"id": 3, "group_name": "Pilze"}, {"id": 4, "group_name": None},
    ])
    assert groups == {"Pasta": [1, 2], "Pilze": [3]}
    rows = pref_rows("u1", groups, likes=["Pasta"], dislikes=["Pilze"])
    assert rows == [
        {"user_id": "u1", "ingredient_id": 1, "pref": "LIKE"},
        {"user_id": "u1", "ingredient_id": 2, "pref": "LIKE"},
        {"user_id": "u1", "ingredient_id": 3, "pref": "DISLIKE"},
    ]


def test_antworten_aus_datenbankzeile():
    row = {
        "diet": "vegan", "household_size": 2, "max_cook_minutes": 45, "onboarding_done": True,
        "user_allergen": [{"allergen": {"name": "Soja"}}],
        "user_taste": [{"taste": "würzig"}, {"taste": "frisch"}],
        "user_goal": [{"goal": "günstiger"}],
        "user_ingredient_pref": [
            {"pref": "LIKE", "ingredient": {"group_name": "Reis"}},
            {"pref": "LIKE", "ingredient": {"group_name": "Reis"}},
            {"pref": "DISLIKE", "ingredient": {"group_name": "Oliven"}},
        ],
    }
    a = answers_from_row(row)
    assert a["likes"] == ["Reis"]
    assert a["dislikes"] == ["Oliven"]
    assert a["tastes"] == ["frisch", "würzig"]
    assert a["allergens"] == ["Soja"]
