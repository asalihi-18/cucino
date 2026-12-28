"""Vorrat (Feature 4): Katalog nach Kategorien mit den Mengen der Nutzerin. Ohne Datenbankzugriff, damit es testbar bleibt."""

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
