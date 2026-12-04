"""Rezeptdetail (Feature 6). Ohne Datenbankzugriff, damit es testbar bleibt.

Zutaten für die Haushaltsgröße mit Status je Zutat (ausreichend / teilweise / fehlt), Bedarf und Vorrat.
Ist "Grundzutaten immer da" an, stehen die Grundzutaten nicht in der Liste, sondern darunter
als "Immer vorhanden: ...".
Die Datenbank kennt keine Reihenfolge der Zutaten, deshalb: ausreichend, teilweise, fehlt, je alphabetisch.
"""
from app.services.matching import ENOUGH, MISSING, PARTIAL, match_recipe

STATUS_ORDER = {ENOUGH: 0, PARTIAL: 1, MISSING: 2}  # wie im Design: Vorhandenes oben, Fehlendes unten


def build_detail(recipe: dict, profile: dict, pantry: dict[int, float], *, selected: bool) -> dict:
    """recipe: Ergebnis von recipe_facts mit "recipe_step"; pantry: {ingredient_id: Menge}"""
    staples_on = profile["staples_always_available"]
    match = match_recipe(
        recipe["ingredients"],
        pantry,
        base_servings=recipe["base_servings"],
        household_size=profile["household_size"],
        staples_always_available=staples_on,
    )
    is_staple = {i["ingredient_id"]: i["is_staple"] for i in recipe["ingredients"]}
    hide_staple = lambda item: staples_on and is_staple[item.ingredient_id]  # noqa: E731

    return {
        "id": recipe["id"],
        "title": recipe["title"],
        "photo_url": recipe["photo_url"],
        "cook_minutes": recipe["cook_minutes"],
        "difficulty": recipe["difficulty"],
        "taste": recipe["taste"],
        "servings": profile["household_size"],
        "selected": selected,
        "cookable": match.cookable,
        "ingredients": [
            {
                "id": i.ingredient_id,
                "name": i.name,
                "unit": i.unit,
                "need": i.need,
                "have": i.have,
                "status": i.status,
                "missing": i.missing,
            }
            for i in sorted(match.items, key=lambda i: (STATUS_ORDER[i.status], i.name.casefold()))
            if not hide_staple(i)
        ],
        "staples": [i.name for i in match.items if hide_staple(i)],
        "steps": [s["text"] for s in sorted(recipe.get("recipe_step", []), key=lambda s: s["step_no"])],
    }
