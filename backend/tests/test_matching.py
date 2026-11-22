from app.services.matching import ENOUGH, MISSING, PARTIAL, compare, match_recipe, scale_amount


def test_scale_amount():
    assert scale_amount(200, base_servings=2, household_size=4) == 400
    assert scale_amount(250, base_servings=2, household_size=1) == 125


def test_compare_beispiel_aus_konzept():
    # "du hast 250 g, du brauchst 300 g, es fehlen 50 g"
    assert compare(300, 250) == (PARTIAL, 50)
    assert compare(300, 300) == (ENOUGH, 0)
    assert compare(300, 500) == (ENOUGH, 0)
    assert compare(300, 0) == (MISSING, 300)


def _ing(i, name, amount, staple=False, unit="g"):
    return {"ingredient_id": i, "name": name, "unit": unit, "amount": amount, "is_staple": staple}


def test_match_recipe_sofort_kochbar():
    zutaten = [_ing(1, "Spaghetti", 200), _ing(2, "Salz", 2, staple=True)]
    m = match_recipe(zutaten, {1: 250}, base_servings=2, household_size=2)
    assert m.cookable and m.total == 2 and m.sufficient == 2 and m.missing_count == 0


def test_match_recipe_fehlende_zutaten():
    zutaten = [_ing(1, "Spaghetti", 200), _ing(3, "Speck", 100), _ing(4, "Eier", 2, unit="stk")]
    m = match_recipe(zutaten, {1: 150}, base_servings=2, household_size=2)
    assert not m.cookable
    assert [i.status for i in m.items] == [PARTIAL, MISSING, MISSING]
    assert m.items[0].missing == 50
    assert m.sufficient == 0 and m.missing_count == 3


def test_haushaltsgroesse_erhoeht_bedarf():
    zutaten = [_ing(1, "Spaghetti", 200)]
    assert match_recipe(zutaten, {1: 200}, base_servings=2, household_size=2).cookable
    assert not match_recipe(zutaten, {1: 200}, base_servings=2, household_size=4).cookable


def test_grundzutaten_schalter():
    zutaten = [_ing(2, "Salz", 2, staple=True)]
    assert match_recipe(zutaten, {}, base_servings=2, household_size=2, staples_always_available=True).cookable
    assert not match_recipe(zutaten, {}, base_servings=2, household_size=2, staples_always_available=False).cookable
