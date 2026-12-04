"""Sortierung und Persönlichkeit der Vorschläge (Phase 4, 6 und 8).

TODO Phase 6/8: Idee für die Reihenfolge auf der Startseite
  1. Sofort kochbare Rezepte bzw. die mit den wenigsten fehlenden Zutaten zuerst (services/matching.py)
  2. Innerhalb davon höher: Rezepte, die ähnlich zu nach rechts gewischten Rezepten sind
     und zu Rezepten mit Bewertung TASTY
  3. Niedriger: ähnlich zu nach links gewischten Rezepten, TOO_COMPLEX (einfachere bevorzugen),
     BORING (mehr Abwechslung)
  4. NEVER_AGAIN: gar nicht vorschlagen (bleibt aber in der Bibliothek)
Ähnlichkeit: gemeinsame Zutaten, gleiche Geschmacksrichtung, ähnliche Kochzeit.
Die harten Regeln aus services/filtering.py gelten immer zuerst.

Rezepte werden hier als dict mit "ingredient_ids" (set), "taste" und "cook_minutes" übergeben.
"""

# Gewichte der Ähnlichkeit (Summe 1)
W_INGREDIENTS = 0.6
W_TASTE = 0.25
W_TIME = 0.15
TIME_SCALE = 60  # ab 60 Minuten Unterschied zählt die Kochzeit gar nicht mehr als ähnlich


def similarity(recipe_a: dict, recipe_b: dict) -> float:
    """Ähnlichkeit zweier Rezepte zwischen 0 (nichts gemeinsam) und 1 (gleich).

    Zutaten: Anteil gemeinsamer Zutaten (Jaccard), Geschmack: gleich oder nicht, Kochzeit: je näher, desto ähnlicher.
    Grundzutaten wie Salz oder Öl sollten vorher aus "ingredient_ids" entfernt werden, sonst wirkt alles ähnlich.
    """
    a, b = recipe_a["ingredient_ids"], recipe_b["ingredient_ids"]
    ingredients = len(a & b) / len(a | b) if (a or b) else 0.0
    taste = 1.0 if recipe_a["taste"] == recipe_b["taste"] else 0.0
    diff = abs(recipe_a["cook_minutes"] - recipe_b["cook_minutes"])
    time = 1.0 - min(diff / TIME_SCALE, 1.0)
    return round(W_INGREDIENTS * ingredients + W_TASTE * taste + W_TIME * time, 4)


def swipe_priority(
    recipe: dict,
    *,
    liked_ingredient_ids: set[int],
    tastes: set[str],
    liked_recipes: list[dict],
    disliked_recipes: list[dict],
) -> float:
    """Reihenfolge der Swipe-Karten: Was wahrscheinlich gefällt, kommt zuerst.

    + Lieblingszutaten aus dem Fragebogen (höchstens 3 zählen)
    + bevorzugte Geschmacksrichtung
    + ähnlich zu schon nach rechts gewischten Rezepten, − ähnlich zu nach links gewischten
    """
    score = min(len(recipe["ingredient_ids"] & liked_ingredient_ids), 3) * 1.0
    if recipe["taste"] in tastes:
        score += 1.0
    if liked_recipes:
        score += 1.5 * max(similarity(recipe, r) for r in liked_recipes)
    if disliked_recipes:
        score -= 1.5 * max(similarity(recipe, r) for r in disliked_recipes)
    return score


def score_recipe(
    recipe: dict,
    *,
    liked_ingredient_ids: set[int],
    tastes: set[str],
    liked_recipes: list[dict],
    disliked_recipes: list[dict],
) -> float:
    """Persönliche Vorliebe für die Rezepte-Seite (Phase 6): dieselben Signale wie beim Swipen.

    Ein nach rechts gewischtes Rezept ist zu sich selbst ähnlich (1.0) und rutscht dadurch nach oben,
    ein nach links gewischtes nach unten.
    TODO Phase 8: Bewertungen einbeziehen (TASTY höher, TOO_COMPLEX einfachere bevorzugen, BORING mehr Abwechslung).
    """
    return swipe_priority(
        recipe,
        liked_ingredient_ids=liked_ingredient_ids,
        tastes=tastes,
        liked_recipes=liked_recipes,
        disliked_recipes=disliked_recipes,
    )
