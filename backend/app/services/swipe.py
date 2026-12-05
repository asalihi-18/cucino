"""Auswahl der Swipe-Karten (Feature 3). Ohne Datenbankzugriff, damit es testbar bleibt."""
import random

from app.services.filtering import recipe_allowed, within_cook_time
from app.services.scoring import swipe_priority

JITTER = 0.75  # etwas Zufall, damit nicht immer dieselben Karten in derselben Reihenfolge kommen


def recipe_facts(row: dict) -> dict:
    """Rezeptzeile mit eingebetteten Zutaten (siehe RECIPE_SELECT im Router) -> Rezept mit Zutaten- und Allergen-IDs.

    ingredient_ids: ohne Grundzutaten (für Ähnlichkeit und Lieblingszutaten)
    all_ingredient_ids: alle Zutaten (für "mag ich nicht")
    allergen_ids: Allergene aller Zutaten
    ingredients: Zutaten mit Menge für den Mengenabgleich (services/matching.py)
    """
    items = row.get("recipe_ingredient", [])
    return {
        **{k: v for k, v in row.items() if k != "recipe_ingredient"},
        "ingredients": [
            {
                "ingredient_id": i["ingredient_id"],
                "name": i["ingredient"].get("name"),
                "unit": i["ingredient"].get("unit"),
                "amount": float(i.get("amount") or 0),
                "is_staple": i["ingredient"]["is_staple"],
            }
            for i in items
        ],
        "all_ingredient_ids": {i["ingredient_id"] for i in items},
        "ingredient_ids": {i["ingredient_id"] for i in items if not i["ingredient"]["is_staple"]},
        "allergen_ids": {a["allergen_id"] for i in items for a in i["ingredient"]["ingredient_allergen"]},
    }


def taste_fits(recipe: dict, tastes: set[str]) -> bool:
    """Nur gewählte Geschmacksrichtungen. Keine gewählt = alle passen."""
    return not tastes or recipe["taste"] in tastes


def fits_profile(recipe: dict, profile: dict) -> bool:
    """Harte Regeln (Ernährung, Allergien, "mag ich nicht") plus Kochzeit und Geschmack aus dem Fragebogen.
    Gilt für Swipe und Rezepte-Seite, nicht für die Bibliothek."""
    return recipe_allowed(
        profile_diet=profile["diet"],
        user_allergen_ids=profile["allergen_ids"],
        disliked_ingredient_ids=profile["disliked_ids"],
        recipe_diet=recipe["diet_type"],
        recipe_is_halal=recipe["is_halal"],
        recipe_allergen_ids=recipe["allergen_ids"],
        recipe_ingredient_ids=recipe["all_ingredient_ids"],
    ) and within_cook_time(recipe["cook_minutes"], profile["max_cook_minutes"]) and taste_fits(recipe, profile["tastes"])


def pick_cards(
    recipes: list[dict],
    profile: dict,
    swipes: dict[int, bool],
    count: int = 10,
    rng: random.Random | None = None,
    blocked: set[int] = frozenset(),
) -> list[dict]:
    """Die nächsten Karten: nur passende Rezepte, die noch nicht gewischt wurden, wahrscheinlich Gefallendes zuerst.

    recipes: Ergebnis von recipe_facts
    profile: diet, max_cook_minutes, allergen_ids, liked_ids, disliked_ids, tastes
    swipes:  {recipe_id: liked}
    blocked: "Nicht nochmal" und sehr ähnliche (services/ratings.blocked_ids)
    """
    rng = rng or random.Random()
    by_id = {r["id"]: r for r in recipes}
    liked = [by_id[i] for i, ok in swipes.items() if ok and i in by_id]
    disliked = [by_id[i] for i, ok in swipes.items() if not ok and i in by_id]

    candidates = [r for r in recipes if r["id"] not in swipes and r["id"] not in blocked and fits_profile(r, profile)]
    scored = [
        (
            swipe_priority(
                r,
                liked_ingredient_ids=profile["liked_ids"],
                tastes=profile["tastes"],
                liked_recipes=liked,
                disliked_recipes=disliked,
            )
            + rng.uniform(0, JITTER),
            r,
        )
        for r in candidates
    ]
    scored.sort(key=lambda s: s[0], reverse=True)
    return [r for _, r in scored[:count]]
