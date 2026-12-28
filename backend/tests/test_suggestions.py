from app.services.suggestions import build_suggestions


def _ing(id, amount, staple=False):
    return {"ingredient_id": id, "name": f"Zutat {id}", "unit": "g", "amount": amount, "is_staple": staple}


def _recipe(id, ingredients, *, diet="alles", taste="herzhaft", minutes=30, allergens=()):
    ids = {i["ingredient_id"] for i in ingredients}
    return {
        "id": id, "title": f"Rezept {id}", "photo_url": None, "cook_minutes": minutes, "difficulty": "leicht",
        "diet_type": diet, "is_halal": True, "taste": taste, "base_servings": 2,
        "ingredients": ingredients,
        "ingredient_ids": {i["ingredient_id"] for i in ingredients if not i["is_staple"]},
        "all_ingredient_ids": ids, "allergen_ids": set(allergens),
    }


def _profile(**over):
    p = dict(diet="alles", household_size=2, max_cook_minutes=None, staples_always_available=True,
             allergen_ids=set(), liked_ids=set(), disliked_ids=set(), tastes=set())
    p.update(over)
    return p


def _ids(result):
    return [r["id"] for r in result["recipes"]]


def test_sofort_kochbar_zuerst_dann_wenigste_fehlende():
    recipes = [
        _recipe(1, [_ing(10, 100), _ing(12, 100), _ing(14, 100)]),   # fehlt: 12, 14
        _recipe(2, [_ing(10, 100), _ing(11, 100)]),                  # alles da
        _recipe(3, [_ing(10, 100), _ing(13, 100)]),                  # fehlt: 13
    ]
    res = build_suggestions(recipes, _profile(), pantry={10: 500, 11: 500}, swipes={})
    assert not res["pantry_empty"]
    assert _ids(res) == [2, 3, 1]
    first = res["recipes"][0]
    assert first["cookable"] and first["sufficient"] == 2 and first["missing_count"] == 0


def test_teilweise_vorhanden_zaehlt_als_fehlend():
    # 2 Personen, Basis 2 Portionen: Bedarf 300 g, Vorrat 250 g -> teilweise
    res = build_suggestions([_recipe(1, [_ing(10, 300)])], _profile(), pantry={10: 250}, swipes={})
    r = res["recipes"][0]
    assert (r["sufficient"], r["partial"], r["missing"], r["missing_count"]) == (0, 1, 0, 1)
    assert not r["cookable"]


def test_haushaltsgroesse_wird_umgerechnet():
    # 4 Personen brauchen doppelt so viel: 200 g statt 100 g
    res = build_suggestions([_recipe(1, [_ing(10, 100)])], _profile(household_size=4), pantry={10: 150}, swipes={})
    assert res["recipes"][0]["partial"] == 1
    assert res["recipes"][0]["servings"] == 4


def test_grundzutaten_gelten_als_vorhanden():
    recipe = _recipe(1, [_ing(10, 100), _ing(90, 5, staple=True)])
    res = build_suggestions([recipe], _profile(), pantry={10: 100}, swipes={})
    assert res["recipes"][0]["cookable"]
    res = build_suggestions([recipe], _profile(staples_always_available=False), pantry={10: 100}, swipes={})
    assert not res["recipes"][0]["cookable"]


def test_unpassende_und_nicht_nochmal_fehlen():
    recipes = [
        _recipe(1, [_ing(10, 100)]),
        _recipe(2, [_ing(10, 100)], diet="alles", allergens={3}),     # Allergie
        _recipe(3, [_ing(10, 100)], minutes=90),                       # zu lange
        _recipe(4, [_ing(20, 100)], taste="süß"),                       # "Nicht nochmal"
    ]
    res = build_suggestions(recipes, _profile(allergen_ids={3}, max_cook_minutes=45), pantry={}, swipes={},
                            ratings={4: "NEVER_AGAIN"})
    assert _ids(res) == [1]


def test_leerer_vorrat_sortiert_nach_vorlieben():
    recipes = [
        _recipe(1, [_ing(10, 100)]),
        _recipe(2, [_ing(11, 100), _ing(12, 100), _ing(13, 100)]),
    ]
    res = build_suggestions(recipes, _profile(liked_ids={11}), pantry={}, swipes={})
    assert res["pantry_empty"]
    assert _ids(res) == [2, 1]   # Lieblingszutat zuerst, obwohl mehr Zutaten fehlen


def test_nur_gewaehlte_geschmacksrichtungen():
    recipes = [_recipe(1, [_ing(10, 100)], taste="süß"), _recipe(2, [_ing(11, 100)], taste="herzhaft"),
               _recipe(3, [_ing(12, 100)], taste="würzig")]
    res = build_suggestions(recipes, _profile(tastes={"herzhaft", "würzig"}), pantry={}, swipes={})
    assert sorted(_ids(res)) == [2, 3]
    res = build_suggestions(recipes, _profile(tastes=set()), pantry={}, swipes={})   # nichts gewählt = alle
    assert sorted(_ids(res)) == [1, 2, 3]


def test_links_gewischt_fehlt_aehnliche_rutschen_nach_unten():
    recipes = [
        _recipe(1, [_ing(10, 100), _ing(11, 100)]),   # links gewischt
        _recipe(2, [_ing(20, 100), _ing(21, 100)]),
        _recipe(3, [_ing(10, 100), _ing(11, 100)]),   # ähnlich wie 1
    ]
    res = build_suggestions(recipes, _profile(), pantry={50: 1}, swipes={1: False})
    assert _ids(res) == [2, 3]


def test_links_gewischt_bleibt_wenn_ausgewaehlt():
    res = build_suggestions([_recipe(1, [_ing(10, 100)])], _profile(), pantry={}, swipes={1: False},
                            selected_ids={1})
    assert _ids(res) == [1]


def test_auswahl_wird_markiert():
    recipes = [_recipe(1, [_ing(10, 100)]), _recipe(2, [_ing(11, 100)])]
    res = build_suggestions(recipes, _profile(), pantry={}, swipes={}, selected_ids={2})
    assert {r["id"]: r["selected"] for r in res["recipes"]} == {1: False, 2: True}


# ---------- "Bald verbrauchen" ----------
def _use_soon_recipes():
    return [
        _recipe(1, [_ing(10, 100)]),                                          # alles da
        _recipe(2, [_ing(20, 100), _ing(30, 100), _ing(31, 100)]),            # nutzt 20, es fehlen 2
        _recipe(3, [_ing(20, 100), _ing(30, 100)]),                           # nutzt 20, es fehlt 1
        _recipe(4, [_ing(10, 100), _ing(32, 100)]),                           # es fehlt 1
    ]


def test_bald_verbrauchen_zaehlt_wie_eine_fehlende_zutat_weniger():
    pantry = {10: 500, 20: 500}
    ohne = build_suggestions(_use_soon_recipes(), _profile(), pantry, swipes={})
    assert _ids(ohne)[0] == 1 and _ids(ohne)[-1] == 2
    mit = build_suggestions(_use_soon_recipes(), _profile(), pantry, swipes={}, use_soon={20})
    # 1 und 3 stehen gleich (0), dann zuerst sofort kochbar; 2 zieht mit 4 gleich (1), 4 hat weniger fehlend
    assert _ids(mit) == [1, 3, 4, 2]
    assert {r["id"]: r["rescues"] for r in mit["recipes"]} == {1: [], 2: ["Zutat 20"], 3: ["Zutat 20"], 4: []}


def test_ziel_weniger_wegwerfen_zaehlt_doppelt():
    res = build_suggestions(_use_soon_recipes(), _profile(goals={"weniger wegwerfen"}), {10: 500, 20: 500},
                            swipes={}, use_soon={20})
    assert _ids(res) == [3, 1, 2, 4]


def test_bald_verbrauchen_hebt_harte_regeln_nicht_auf():
    recipes = [_recipe(1, [_ing(20, 100)], allergens=[1]), _recipe(2, [_ing(20, 100)], diet="alles")]
    res = build_suggestions(recipes, _profile(diet="vegan", allergen_ids={1}), {20: 500}, swipes={}, use_soon={20})
    assert _ids(res) == []


def test_bald_verbrauchen_ohne_vorrat_oder_als_grundzutat_zaehlt_nicht():
    recipes = [_recipe(1, [_ing(20, 100), _ing(40, 5, staple=True)])]
    res = build_suggestions(recipes, _profile(), {10: 1, 40: 100}, swipes={}, use_soon={20, 40})
    assert res["recipes"][0]["rescues"] == []
    res = build_suggestions(recipes, _profile(staples_always_available=False), {40: 100}, swipes={}, use_soon={40})
    assert res["recipes"][0]["rescues"] == ["Zutat 40"]
