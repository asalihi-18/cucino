"""Vorrat (Feature 4): Katalog nach Kategorien mit den Mengen der Nutzerin. Ohne Datenbankzugriff, damit es testbar bleibt."""

from app.services.suggestions import match_for

MAX_AMOUNT = 100_000  # Obergrenze gegen Tippfehler (100 kg / 100 l / 100000 Stück)


def group_catalog(
    categories: list[dict],
    ingredients: list[dict],
    pantry: dict[int, float],
    use_soon: set[int] = frozenset(),
) -> list[dict]:
    """Zutaten nach Kategorie (Reihenfolge der Tabelle category), innerhalb alphabetisch.

    categories:  [{"id", "name"}]
    ingredients: [{"id", "name", "unit", "is_staple", "category_id"}]
    pantry:      {ingredient_id: Menge}
    use_soon:    als "Bald verbrauchen" markierte Zutaten
    Leere Kategorien fallen weg.
    """
    result = []
    for cat in categories:
        items = sorted(
            (
                {
                    "id": i["id"],
                    "name": i["name"],
                    "unit": i["unit"],
                    "is_staple": i["is_staple"],
                    "amount": pantry.get(i["id"], 0),
                    "use_soon": i["id"] in use_soon,
                }
                for i in ingredients
                if i["category_id"] == cat["id"]
            ),
            key=lambda x: x["name"].lower(),
        )
        if items:
            result.append({"name": cat["name"], "items": items})
    return result


def cooked_changes(recipe: dict, profile: dict, pantry: dict[int, float], use_soon: set[int] = frozenset()) -> list[dict]:
    """Was sich im Vorrat ändert, wenn das Gericht gekocht wurde (Mengen für die Haushaltsgröße), alphabetisch.

    Nur Zutaten, die im Vorrat sind. Reicht der Vorrat nicht, bleibt 0 übrig (aufgebraucht), nie weniger.
    Grundzutaten bleiben unverändert, solange "Grundzutaten immer da" an ist.
    """
    staples = {i["ingredient_id"] for i in recipe["ingredients"] if i["is_staple"]} \
        if profile["staples_always_available"] else set()
    changes = []
    for item in match_for(recipe, profile, pantry).items:
        before = pantry.get(item.ingredient_id, 0)
        if before <= 0 or item.ingredient_id in staples:
            continue
        changes.append({
            "id": item.ingredient_id,
            "name": item.name,
            "unit": item.unit,
            "before": before,
            "after": max(0, round(before - item.need, 2)),
            "use_soon": item.ingredient_id in use_soon,
        })
    return sorted(changes, key=lambda c: c["name"].casefold())
