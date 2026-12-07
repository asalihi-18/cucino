"""Einkaufsliste: nur die fehlenden Mengen, über alle gewählten Gerichte addiert, Vorrat nur einmal abgezogen."""


def build_shopping_list(
    selections: dict[int, dict[int, float]],
    pantry: dict[int, float],
    staple_ids: set[int] | None = None,
    staples_always_available: bool = True,
) -> dict[int, dict]:
    """
    selections: {selection_id: {ingredient_id: benötigte Menge für die Haushaltsgröße}}
    pantry:     {ingredient_id: Menge im Vorrat}

    Rückgabe: {ingredient_id: {"missing": Menge, "sources": {selection_id: Menge}}}
    Beispiel: zwei Gerichte brauchen je 200 g Nudeln, Vorrat 300 g -> missing 100.
    """
    staple_ids = staple_ids or set()
    total: dict[int, float] = {}
    sources: dict[int, dict[int, float]] = {}
    for selection_id, needs in selections.items():
        for ingredient_id, amount in needs.items():
            if staples_always_available and ingredient_id in staple_ids:
                continue
            total[ingredient_id] = total.get(ingredient_id, 0.0) + amount
            sources.setdefault(ingredient_id, {})[selection_id] = amount

    result = {}
    for ingredient_id, need in total.items():
        missing = round(need - pantry.get(ingredient_id, 0.0), 2)
        if missing > 0:
            result[ingredient_id] = {"missing": missing, "sources": sources[ingredient_id]}
    return result


# ---------- Supermarktabteilungen ----------
# Die Datenbank-Kategorien Gemüse und Obst bilden zusammen die Abteilung "Obst & Gemüse" (wie im Design).
SECTION_OF = {"Gemüse": "Obst & Gemüse", "Obst": "Obst & Gemüse"}
# Reihenfolge, in der man durch den Laden geht
SECTION_ORDER = [
    "Obst & Gemüse", "Fleisch & Fisch", "Milch & Eier", "Backwaren",
    "Getreide & Nudeln", "Konserven", "Gewürze", "Sonstiges",
]


def section_for(category_name: str | None) -> str:
    """Name der Datenbank-Kategorie -> Supermarktabteilung."""
    return SECTION_OF.get(category_name, category_name) or "Sonstiges"


def group_by_section(items: list[dict]) -> list[dict]:
    """items: [{"name", "section", ...}] -> [{"name": Abteilung, "items": [...]}].
    Abteilungen in Ladenreihenfolge, Artikel innerhalb alphabetisch."""
    by_section: dict[str, list[dict]] = {}
    for item in items:
        by_section.setdefault(item["section"], []).append(item)
    order = {name: i for i, name in enumerate(SECTION_ORDER)}
    names = sorted(by_section, key=lambda n: (order.get(n, len(order)), n))
    return [{"name": n, "items": sorted(by_section[n], key=lambda x: x["name"].casefold())} for n in names]


# ---------- Abgleich mit der Tabelle shopping_item ----------
AMOUNT_TOLERANCE = 0.005


def plan_sync(existing: dict[int, dict], computed: dict[int, dict]) -> dict:
    """Was muss in shopping_item geändert werden, damit die Tabelle zur berechneten Liste passt?

    existing: {ingredient_id: {"id", "amount_missing", "checked"}}  (aktuelle Zeilen der Person)
    computed: Ergebnis von build_shopping_list
    Rückgabe: {"delete": [item_id], "insert": [ingredient_id], "update": {item_id: {"amount_missing", "checked"}}}

    Hat sich die fehlende Menge geändert (z. B. weil ein Gericht dazukam), wird der Haken zurückgenommen:
    Er galt für die alte Menge. Gleiche Menge = Haken bleibt.
    """
    delete = [row["id"] for ingredient_id, row in existing.items() if ingredient_id not in computed]
    insert = [ingredient_id for ingredient_id in computed if ingredient_id not in existing]
    update = {}
    for ingredient_id, row in existing.items():
        if ingredient_id in computed:
            new_amount = computed[ingredient_id]["missing"]
            if abs(float(row["amount_missing"]) - new_amount) > AMOUNT_TOLERANCE:
                update[row["id"]] = {"amount_missing": new_amount, "checked": False}
    return {"delete": delete, "insert": insert, "update": update}
