from app.services.shopping_list import group_by_section, plan_sync, section_for


def test_abteilung_obst_und_gemuese_werden_zusammengefasst():
    assert section_for("Gemüse") == "Obst & Gemüse"
    assert section_for("Obst") == "Obst & Gemüse"
    assert section_for("Konserven") == "Konserven"
    assert section_for(None) == "Sonstiges"


def test_abteilungen_in_ladenreihenfolge_und_artikel_alphabetisch():
    items = [
        {"name": "Reis", "section": "Getreide & Nudeln"},
        {"name": "Zitrone", "section": "Obst & Gemüse"},
        {"name": "Hähnchenbrust", "section": "Fleisch & Fisch"},
        {"name": "Gurke", "section": "Obst & Gemüse"},
    ]
    gruppen = group_by_section(items)
    assert [g["name"] for g in gruppen] == ["Obst & Gemüse", "Fleisch & Fisch", "Getreide & Nudeln"]
    assert [i["name"] for i in gruppen[0]["items"]] == ["Gurke", "Zitrone"]


def test_neue_zutat_wird_eingefuegt_und_nicht_mehr_benoetigte_geloescht():
    existing = {1: {"id": 10, "amount_missing": 100, "checked": False}}
    computed = {2: {"missing": 50, "sources": {5: 50}}}
    plan = plan_sync(existing, computed)
    assert plan == {"delete": [10], "insert": [2], "update": {}}


def test_gleiche_menge_behaelt_den_haken():
    existing = {1: {"id": 10, "amount_missing": 150, "checked": True}}
    computed = {1: {"missing": 150.0, "sources": {5: 150}}}
    assert plan_sync(existing, computed) == {"delete": [], "insert": [], "update": {}}


def test_geaenderte_menge_nimmt_den_haken_zurueck():
    existing = {1: {"id": 10, "amount_missing": 150, "checked": True}}
    computed = {1: {"missing": 250, "sources": {5: 150, 6: 100}}}
    plan = plan_sync(existing, computed)
    assert plan["update"] == {10: {"amount_missing": 250, "checked": False}}
