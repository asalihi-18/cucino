"""Bibliothek (Feature 9). Ohne Datenbankzugriff, damit es testbar bleibt.

Alle Rezepte der App, auch die vorgeschlagenen, zum freien Stöbern.
Laut Konzept fehlen nur Rezepte mit unverträglichen Zutaten (Allergene) oder unpassender Ernährungsweise.
Alles andere bleibt sichtbar: links gewischte, "Nicht nochmal" und Rezepte außerhalb der Kochzeit.
Suche und Filter (Kochzeit, Ernährungsweise, Geschmack, Gefällt mir, bereits gekocht) passieren im Frontend.
"""
from app.services.filtering import diet_allows
from app.services.suggestions import card, match_for


def library_allows(recipe: dict, profile: dict) -> bool:
    """Nur die harte Regel aus dem Konzept: Ernährungsweise und Allergene."""
    return (
        diet_allows(profile["diet"], recipe["diet_type"], recipe["is_halal"])
        and not recipe["allergen_ids"] & profile["allergen_ids"]
    )


def build_library(
    recipes: list[dict],
    profile: dict,
    pantry: dict[int, float],
    swipes: dict[int, bool],
    *,
    selected_ids: set[int] = frozenset(),
    ratings: dict[int, str] | None = None,
) -> list[dict]:
    """recipes: Ergebnis von recipe_facts; swipes: {recipe_id: liked}; ratings: {recipe_id: neueste Bewertung}.

    Jede Karte hat zusätzlich diet_type, is_halal, liked ("Gefällt mir" = nach rechts gewischt),
    cooked (schon gekocht) und rating (neueste Bewertung oder None). Sortiert nach Name.
    """
    ratings = ratings or {}
    rows = [
        {
            **card(r, match_for(r, profile, pantry), profile, selected_ids),
            "diet_type": r["diet_type"],
            "is_halal": r["is_halal"],
            "liked": swipes.get(r["id"]) is True,
            "cooked": r["id"] in ratings,     # jedes gekochte Gericht hat eine Bewertung (routers/ratings.py)
            "rating": ratings.get(r["id"]),
        }
        for r in recipes
        if library_allows(r, profile)
    ]
    rows.sort(key=lambda c: c["title"].casefold())
    return rows
