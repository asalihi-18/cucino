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
