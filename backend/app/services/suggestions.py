"""Passende Rezepte für die Startseite (Feature 5). Ohne Datenbankzugriff, damit es testbar bleibt.

Reihenfolge laut Konzept: zuerst Rezepte, die sofort kochbar sind oder bei denen am wenigsten fehlt;
innerhalb davon zählen Swipes und Vorlieben (services/scoring.py).
Ist der Vorrat noch leer, sagt der Mengenabgleich nichts aus, dann entscheiden nur die Vorlieben.
Links gewischte Rezepte erscheinen hier nicht (ähnliche rutschen über scoring.py nach unten),
ebenso "Nicht nochmal" und sehr ähnliche (services/ratings.py). In der Bibliothek bleiben sie auffindbar.
Bewertungen nach dem Kochen verschieben die Reihenfolge (services/ratings.py).
"""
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
) -> dict:
    """recipes: Ergebnis von recipe_facts; pantry: {ingredient_id: Menge}; swipes: {recipe_id: liked};
    ratings: {recipe_id: neueste Bewertung}"""
    ratings = ratings or {}
    by_id = {r["id"]: r for r in recipes}
    liked = [by_id[i] for i, ok in swipes.items() if ok and i in by_id]
    disliked = [by_id[i] for i, ok in swipes.items() if not ok and i in by_id]
    tasty = [by_id[i] for i, v in ratings.items() if v == TASTY and i in by_id]
    boring = [by_id[i] for i, v in ratings.items() if v == BORING and i in by_id]
    prefer_easy = TOO_COMPLEX in ratings.values()
    blocked = blocked_ids(recipes, ratings)
    pantry_empty = not any(v > 0 for v in pantry.values())

    rows = []
    for r in recipes:
        # Harte Regeln, "Nicht nochmal" (und sehr ähnliche) und links gewischt (bleiben nur in der Bibliothek).
        # Ein bereits ausgewähltes Rezept bleibt sichtbar, damit man es wieder abwählen kann.
        if not fits_profile(r, profile):
            continue
        if (r["id"] in blocked or swipes.get(r["id"]) is False) and r["id"] not in selected_ids:
            continue
        match = match_recipe(
            r["ingredients"],
            pantry,
            base_servings=r["base_servings"],
            household_size=profile["household_size"],
            staples_always_available=profile["staples_always_available"],
        )
        pref = score_recipe(
            r,
            liked_ingredient_ids=profile["liked_ids"],
            tastes=profile["tastes"],
            liked_recipes=liked,
            disliked_recipes=disliked,
        ) + rating_bonus(r, tasty=tasty, boring=boring, prefer_easy=prefer_easy)
        rows.append((r, match, pref))

    if pantry_empty:
        rows.sort(key=lambda x: -x[2])
    else:
        rows.sort(key=lambda x: (x[1].missing_count, -x[2]))

    return {
        "pantry_empty": pantry_empty,
        "recipes": [
            {
                "id": r["id"],
                "title": r["title"],
                "photo_url": r["photo_url"],
                "cook_minutes": r["cook_minutes"],
                "difficulty": r["difficulty"],
                "taste": r["taste"],
                "servings": profile["household_size"],
                "total": m.total,
                "sufficient": m.sufficient,
                "partial": sum(1 for i in m.items if i.status == PARTIAL),
                "missing": sum(1 for i in m.items if i.status == MISSING),
                "missing_count": m.missing_count,   # teilweise + fehlt = "2 Zutaten fehlen"
                "cookable": m.cookable,
                "selected": r["id"] in selected_ids,
            }
            for r, m, _ in rows
        ],
    }

