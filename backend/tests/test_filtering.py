from app.services.filtering import diet_allows, recipe_allowed


def test_diet_allows():
    assert diet_allows("alles", "alles", False)
    assert diet_allows("vegetarisch", "vegan", False)
    assert diet_allows("vegetarisch", "vegetarisch", False)
    assert not diet_allows("vegetarisch", "alles", True)
    assert diet_allows("vegan", "vegan", False)
    assert not diet_allows("vegan", "vegetarisch", True)
    assert diet_allows("halal", "alles", True)
    assert not diet_allows("halal", "alles", False)


def _kwargs(**over):
    base = dict(profile_diet="alles", user_allergen_ids=set(), disliked_ingredient_ids=set(),
                recipe_diet="alles", recipe_is_halal=True, recipe_allergen_ids=set(), recipe_ingredient_ids={1, 2})
    base.update(over)
    return base


def test_allergen_ist_harte_regel():
    assert recipe_allowed(**_kwargs())
    assert not recipe_allowed(**_kwargs(user_allergen_ids={3}, recipe_allergen_ids={3, 4}))
    assert recipe_allowed(**_kwargs(user_allergen_ids={5}, recipe_allergen_ids={3, 4}))


def test_nicht_moegen_wird_ausgeschlossen():
    assert not recipe_allowed(**_kwargs(disliked_ingredient_ids={2}))
    assert recipe_allowed(**_kwargs(disliked_ingredient_ids={9}))


def test_ernaehrung_wird_geprueft():
    assert not recipe_allowed(**_kwargs(profile_diet="vegan", recipe_diet="vegetarisch"))
