"""Harte Filterregel: Diese Regeln dürfen NIE von Vorlieben, Swipe, Bewertung oder Vorrat überstimmt werden."""


def diet_allows(profile_diet: str, recipe_diet: str, recipe_is_halal: bool) -> bool:
    """Passt das Rezept zur Ernährungsweise im Profil?

    profile_diet: alles | vegetarisch | vegan | halal
    recipe_diet:  alles | vegetarisch | vegan   (Halal steht getrennt in recipe.is_halal)
    """
    if profile_diet == "alles":
        return True
    if profile_diet == "vegetarisch":
        return recipe_diet in ("vegetarisch", "vegan")
    if profile_diet == "vegan":
        return recipe_diet == "vegan"
    if profile_diet == "halal":
        return recipe_is_halal
    raise ValueError(f"Unbekannte Ernährungsweise: {profile_diet}")


def within_cook_time(recipe_minutes: int, max_cook_minutes: int | None) -> bool:
    """Passt die Kochzeit zum Profil? None heißt "60+ min", also keine Obergrenze.

    Keine harte Regel wie Allergien, aber beim Swipen werden nur Rezepte innerhalb der Kochzeit gezeigt.
    """
    return max_cook_minutes is None or recipe_minutes <= max_cook_minutes


def recipe_allowed(
    *,
    profile_diet: str,
    user_allergen_ids: set[int],
    disliked_ingredient_ids: set[int],
    recipe_diet: str,
    recipe_is_halal: bool,
    recipe_allergen_ids: set[int],
    recipe_ingredient_ids: set[int],
) -> bool:
    """True, wenn das Rezept vorgeschlagen werden darf.

    recipe_allergen_ids ergibt sich aus den Zutaten (Tabelle ingredient_allergen).
    """
    if not diet_allows(profile_diet, recipe_diet, recipe_is_halal):
        return False
    if recipe_allergen_ids & user_allergen_ids:
        return False
    if recipe_ingredient_ids & disliked_ingredient_ids:
        return False
    return True
