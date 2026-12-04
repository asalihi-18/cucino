from app.services.recipe_detail import build_detail


def _ing(id, name, amount, unit="g", staple=False):
    return {"ingredient_id": id, "name": name, "unit": unit, "amount": amount, "is_staple": staple}


RECIPE = {
    "id": 7, "title": "Hähnchen-Spinat-Pfanne", "photo_url": None, "cook_minutes": 25, "difficulty": "leicht",
    "taste": "herzhaft", "base_servings": 2,
    "ingredients": [
        _ing(1, "Hähnchenbrust", 300), _ing(2, "Spinat", 300), _ing(3, "Zitrone", 1, unit="stk"),
        _ing(90, "Salz", 2, staple=True), _ing(91, "Pfeffer", 1, staple=True),
    ],
    "recipe_step": [{"step_no": 2, "text": "Spinat unterheben."}, {"step_no": 1, "text": "Hähnchen anbraten."}],
}


def _profile(**over):
    return {"household_size": 2, "staples_always_available": True, **over}


def test_status_je_zutat_mit_bedarf_und_vorrat():
    d = build_detail(RECIPE, _profile(), {1: 400, 2: 250}, selected=True)
    by_name = {i["name"]: i for i in d["ingredients"]}
    assert (by_name["Hähnchenbrust"]["status"], by_name["Hähnchenbrust"]["need"], by_name["Hähnchenbrust"]["have"]) \
        == ("ausreichend", 300, 400)
    assert (by_name["Spinat"]["status"], by_name["Spinat"]["missing"]) == ("teilweise", 50)
    assert (by_name["Zitrone"]["status"], by_name["Zitrone"]["have"]) == ("fehlt", 0)
    assert d["selected"] and not d["cookable"]
    assert list(by_name) == ["Hähnchenbrust", "Spinat", "Zitrone"]   # ausreichend, teilweise, fehlt


def test_grundzutaten_unter_der_liste_wenn_immer_da():
    d = build_detail(RECIPE, _profile(), {}, selected=False)
    assert sorted(i["name"] for i in d["ingredients"]) == ["Hähnchenbrust", "Spinat", "Zitrone"]
    assert d["staples"] == ["Salz", "Pfeffer"]
    d = build_detail(RECIPE, _profile(staples_always_available=False), {}, selected=False)
    assert len(d["ingredients"]) == 5 and d["staples"] == []


def test_mengen_fuer_haushaltsgroesse_und_schritte_sortiert():
    d = build_detail(RECIPE, _profile(household_size=3), {}, selected=False)
    assert d["servings"] == 3
    assert d["ingredients"][0]["need"] == 450
    assert d["steps"] == ["Hähnchen anbraten.", "Spinat unterheben."]
