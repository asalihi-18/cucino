"""Bewertung nach dem Kochen (Feature 8). Ohne Datenbankzugriff, damit es testbar bleibt.

Hat geschmeckt (TASTY):    das Gericht und ähnliche kommen weiter oben
Zu aufwendig (TOO_COMPLEX): einfachere und schnellere Gerichte werden bevorzugt
Zu langweilig (BORING):    mehr Abwechslung, Ähnliches rutscht nach unten
Nicht nochmal (NEVER_AGAIN): das Gericht und sehr ähnliche werden nicht mehr vorgeschlagen
                             (Rezepte-Seite und Swipe), in der Bibliothek bleiben sie auffindbar
Wurde ein Gericht mehrmals bewertet, zählt die neueste Bewertung.
"""
from app.services.scoring import similarity

TASTY = "TASTY"
TOO_COMPLEX = "TOO_COMPLEX"
BORING = "BORING"
NEVER_AGAIN = "NEVER_AGAIN"
RATINGS = (TASTY, TOO_COMPLEX, BORING, NEVER_AGAIN)

VERY_SIMILAR = 0.8  # ab dieser Ähnlichkeit (services/scoring.py) gilt ein Rezept als "sehr ähnlich"
DIFFICULTY_RANK = {"leicht": 0, "mittel": 1, "schwer": 2}
EASY_TIME = 60  # Minuten: ab hier zählt ein Gericht bei der Kochzeit als gar nicht mehr "schnell"


def latest_ratings(rows: list[dict]) -> dict[int, str]:
    """Zeilen aus recipe_selection (recipe_id, rating, cooked_at) -> {recipe_id: neueste Bewertung}."""
    rated = sorted((r for r in rows if r.get("rating")), key=lambda r: r.get("cooked_at") or "")
    return {r["recipe_id"]: r["rating"] for r in rated}


def blocked_ids(recipes: list[dict], ratings: dict[int, str]) -> set[int]:
    """Rezepte, die nicht mehr vorgeschlagen werden: "Nicht nochmal" und alle sehr ähnlichen."""
    never = [r for r in recipes if ratings.get(r["id"]) == NEVER_AGAIN]
    return {
        r["id"] for r in recipes
        if ratings.get(r["id"]) == NEVER_AGAIN or any(similarity(r, n) >= VERY_SIMILAR for n in never)
    }


def ease(recipe: dict) -> float:
    """Wie einfach ein Gericht ist: 1 = leicht und schnell, 0 = schwer und 60 Minuten oder länger."""
    difficulty = 1 - DIFFICULTY_RANK.get(recipe["difficulty"], 1) / 2
    time = 1 - min(recipe["cook_minutes"], EASY_TIME) / EASY_TIME
    return (difficulty + time) / 2


def rating_bonus(recipe: dict, *, tasty: list[dict], boring: list[dict], prefer_easy: bool) -> float:
    """Zusätzliche Punkte für die Reihenfolge auf der Rezepte-Seite (siehe scoring.score_recipe)."""
    score = 0.0
    if tasty:
        score += 1.5 * max(similarity(recipe, r) for r in tasty)
    if boring:
        score -= 1.0 * max(similarity(recipe, r) for r in boring)
    if prefer_easy:
        score += 1.5 * ease(recipe)
    return score
