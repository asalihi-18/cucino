"""Sortierung und Persönlichkeit der Vorschläge (Phase 4, 6 und 8).

TODO: Idee für die Reihenfolge auf der Startseite
  1. Sofort kochbare Rezepte bzw. die mit den wenigsten fehlenden Zutaten zuerst (services/matching.py)
  2. Innerhalb davon höher: Rezepte, die ähnlich zu nach rechts gewischten Rezepten sind
     und zu Rezepten mit Bewertung TASTY
  3. Niedriger: ähnlich zu nach links gewischten Rezepten, TOO_COMPLEX (einfachere bevorzugen),
     BORING (mehr Abwechslung)
  4. NEVER_AGAIN: gar nicht vorschlagen (bleibt aber in der Bibliothek)
Ähnlichkeit: gemeinsame Zutaten, gleiche Geschmacksrichtung, ähnliche Kochzeit.
Die harten Regeln aus services/filtering.py gelten immer zuerst.
"""


def similarity(recipe_a: dict, recipe_b: dict) -> float:
    raise NotImplementedError("Phase 4")


def score_recipe(recipe: dict, match, swipes: list[dict], ratings: list[dict]) -> float:
    raise NotImplementedError("Phase 6/8")
