"""Umwandlung zwischen Fragebogen-Antworten und den Datenbanktabellen. Ohne Datenbankzugriff, damit es testbar bleibt."""


def group_ids(rows: list[dict]) -> dict[str, list[int]]:
    """Zeilen aus ingredient (id, group_name) -> {"Pasta": [12, 13, ...], ...}"""
    groups: dict[str, list[int]] = {}
    for r in rows:
        if r.get("group_name"):
            groups.setdefault(r["group_name"], []).append(r["id"])
    return groups


def pref_rows(user_id: str, groups: dict[str, list[int]], likes: list[str], dislikes: list[str]) -> list[dict]:
    """Ein Eintrag in user_ingredient_pref für jede Zutat der gewählten Gruppen."""
    rows = []
    for pref, names in (("LIKE", likes), ("DISLIKE", dislikes)):
        for name in names:
            for ingredient_id in groups.get(name, []):
                rows.append({"user_id": user_id, "ingredient_id": ingredient_id, "pref": pref})
    return rows


def answers_from_row(row: dict) -> dict:
    """Profilzeile mit eingebetteten Tabellen (siehe PROFILE_SELECT im Router) -> Antworten wie im Fragebogen."""

    def groups_with(pref: str) -> list[str]:
        names = (p["ingredient"]["group_name"] for p in row.get("user_ingredient_pref", []) if p["pref"] == pref)
        return sorted({n for n in names if n})

    return {
        "diet": row["diet"],
        "household_size": row["household_size"],
        "max_cook_minutes": row["max_cook_minutes"],
        "onboarding_done": row["onboarding_done"],
        "allergens": sorted(a["allergen"]["name"] for a in row.get("user_allergen", [])),
        "likes": groups_with("LIKE"),
        "dislikes": groups_with("DISLIKE"),
        "tastes": sorted(t["taste"] for t in row.get("user_taste", [])),
        "goals": sorted(g["goal"] for g in row.get("user_goal", [])),
    }
