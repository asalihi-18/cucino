"""Passende Rezepte für die Startseite (Feature 5). Ohne Datenbankzugriff, damit es testbar bleibt.

Reihenfolge laut Konzept: zuerst Rezepte, die sofort kochbar sind oder bei denen am wenigsten fehlt;
innerhalb davon zählen Swipes und Vorlieben (services/scoring.py).
"Bald verbrauchen": Jede markierte Zutat, die ein Rezept verwendet, zählt so, als würde eine Zutat weniger fehlen.
Mit dem persönlichen Ziel "weniger wegwerfen" zählt sie doppelt. Bei Gleichstand kommt zuerst, wo weniger fehlt.
Ist der Vorrat noch leer, sagt der Mengenabgleich nichts aus, dann entscheiden nur die Vorlieben.
Links gewischte Rezepte erscheinen hier nicht (ähnliche rutschen über scoring.py nach unten),
ebenso "Nicht nochmal" und sehr ähnliche (services/ratings.py). In der Bibliothek bleiben sie auffindbar.
Bewertungen nach dem Kochen (services/ratings.py) und persönliche Ziele (services/goals.py) verschieben die Reihenfolge.
"""
from app.services.goals import LESS_WASTE, goal_bonus, goal_labels
from app.services.matching import MISSING, PARTIAL, match_recipe
from app.services.ratings import BORING, TASTY, TOO_COMPLEX, blocked_ids, rating_bonus
from app.services.scoring import score_recipe
from app.services.swipe import fits_profile


def build_suggestions(
    recipes: list[dict],
    profile: dict,
    pantry: dict[int, float],
    swipes: dict[int, bool],
    *,
    selected_ids: set[int] = frozenset(),
    ratings: dict[int, str] | None = None,
    use_soon: set[int] = frozenset(),
) -> dict:
    """recipes: Ergebnis von recipe_facts; pantry: {ingredient_id: Menge}; swipes: {recipe_id: liked};
    ratings: {recipe_id: neueste Bewertung}; use_soon: als "Bald verbrauchen" markierte Zutaten"""
    ratings = ratings or {}
    by_id = {r["id"]: r for r in recipes}
    liked = [by_id[i] for i, ok in swipes.items() if ok and i in by_id]
    disliked = [by_id[i] for i, ok in swipes.items() if not ok and i in by_id]
    tasty = [by_id[i] for i, v in ratings.items() if v == TASTY and i in by_id]
    boring = [by_id[i] for i, v in ratings.items() if v == BORING and i in by_id]
    prefer_easy = TOO_COMPLEX in ratings.values()
    blocked = blocked_ids(recipes, ratings)
    goals = profile.get("goals", set())
    use_soon_weight = 2 if LESS_WASTE in goals else 1
    pantry_empty = not any(v > 0 for v in pantry.values())

    rows = []
    for r in recipes:
        # Harte Regeln, "Nicht nochmal" (und sehr ähnliche) und links gewischt (bleiben nur in der Bibliothek).
        # Ein bereits ausgewähltes Rezept bleibt sichtbar, damit man es wieder abwählen kann.
        if not fits_profile(r, profile):
            continue
        if (r["id"] in blocked or swipes.get(r["id"]) is False) and r["id"] not in selected_ids:
            continue
        match = match_for(r, profile, pantry)
        pref = score_recipe(
            r,
            liked_ingredient_ids=profile["liked_ids"],
            tastes=profile["tastes"],
            liked_recipes=liked,
            disliked_recipes=disliked,
        ) + rating_bonus(r, tasty=tasty, boring=boring, prefer_easy=prefer_easy) + goal_bonus(r, goals)
        rows.append((r, match, pref, rescued_items(r, match, profile, use_soon)))

    if pantry_empty:
        rows.sort(key=lambda x: -x[2])
    else:
        rows.sort(key=lambda x: (x[1].missing_count - use_soon_weight * len(x[3]), x[1].missing_count, -x[2]))

    return {
        "pantry_empty": pantry_empty,
        "recipes": [
            {**card(r, m, profile, selected_ids), "rescues": rescued, "goal_labels": goal_labels(r, goals)}
            for r, m, _, rescued in rows
        ],
    }


def rescued_items(recipe: dict, match, profile: dict, use_soon: set[int]) -> list[str]:
    """Namen der als "Bald verbrauchen" markierten Zutaten, die das Rezept verbraucht (Hinweis auf der Karte).
    Grundzutaten zählen nicht, solange "Grundzutaten immer da" an ist (sie stehen dann nicht im Vorrat)."""
    hidden = {i["ingredient_id"] for i in recipe["ingredients"] if i["is_staple"]} \
        if profile["staples_always_available"] else set()
    return sorted(
        (i.name for i in match.items if i.ingredient_id in use_soon - hidden and i.have > 0),
        key=str.casefold,
    )


def match_for(recipe: dict, profile: dict, pantry: dict[int, float]):
    """Mengenabgleich eines Rezepts für die Haushaltsgröße (services/matching.py)."""
    return match_recipe(
        recipe["ingredients"],
        pantry,
        base_servings=recipe["base_servings"],
        household_size=profile["household_size"],
        staples_always_available=profile["staples_always_available"],
    )


def card(recipe: dict, match, profile: dict, selected_ids: set[int]) -> dict:
    """Daten einer Rezeptkarte (components/RecipeCard.jsx), gleich für Rezepte-Seite und Bibliothek."""
    return {
        "id": recipe["id"],
        "title": recipe["title"],
        "photo_url": recipe["photo_url"],
        "cook_minutes": recipe["cook_minutes"],
        "difficulty": recipe["difficulty"],
        "taste": recipe["taste"],
        "servings": profile["household_size"],
        "total": match.total,
        "sufficient": match.sufficient,
        "partial": sum(1 for i in match.items if i.status == PARTIAL),
        "missing": sum(1 for i in match.items if i.status == MISSING),
        "missing_count": match.missing_count,   # teilweise + fehlt = "2 Zutaten fehlen"
        "cookable": match.cookable,
        "selected": recipe["id"] in selected_ids,
    }
