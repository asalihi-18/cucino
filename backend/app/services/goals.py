"""Persönliche Ziele aus dem Fragebogen (Feature 2) und ihre Wirkung auf die Rezepte-Seite. Ohne Datenbankzugriff.

günstiger:          Rezepte ohne teure Zutaten kommen weiter nach oben. Die Datenbank kennt keine Preise, deshalb gibt
                    es nur eine grobe Einteilung: Was in EXPENSIVE steht, gilt als teuer.
ausgewogen:         Rezepte mit Gemüse oder Obst, einer Eiweißquelle und einer Beilage kommen weiter nach oben.
                    Das ist eine einfache Faustregel und keine Ernährungsberatung.
weniger wegwerfen:  Zutaten mit der Markierung "Bald verbrauchen" zählen doppelt (services/suggestions.py).

Ziele ändern nur die Reihenfolge. Es wird nichts ausgeblendet, und die harten Regeln gelten immer zuerst.
"""
CHEAPER = "günstiger"
BALANCED = "ausgewogen"
LESS_WASTE = "weniger wegwerfen"

GOAL_WEIGHT = 1.5  # gleich stark wie eine Bewertung "Hat geschmeckt" (services/ratings.py)

# Namen wie in der Tabelle ingredient (tests/test_goals.py prüft, dass es sie gibt)
EXPENSIVE = {
    "Garnelen", "Hähnchenbrust", "Lachsfilet", "Putenbrust", "Rinderhack", "Schinken", "Schweinefilet",   # Fleisch, Fisch
    "Feta", "Mozzarella", "Parmesan",                                                                     # Käse
    "Mandeln", "Walnüsse", "Datteln", "Erdnussmus", "Tahini", "Ahornsirup",                               # Nüsse, Süßes
    "Blaubeeren", "Himbeeren", "Quinoa", "Tofu", "Skyr",
}

# Kräuter, Zwiebel, Knoblauch, Ingwer und Zitrone fehlen hier absichtlich: Sie würzen, machen aber keine Gemüseportion.
VEGETABLES_AND_FRUIT = {
    "Blattspinat", "Blumenkohl", "Brokkoli", "Champignons", "Eisbergsalat", "Gurke", "Karotten", "Kürbis", "Lauch",
    "Paprika", "Süßkartoffeln", "Tomaten", "Zucchini", "Passierte Tomaten", "Mais",
    "Äpfel", "Bananen", "Birnen", "Blaubeeren", "Himbeeren", "Orange",
}
PROTEIN = {
    "Garnelen", "Hähnchenbrust", "Lachsfilet", "Putenbrust", "Rinderhack", "Schweinefilet", "Thunfisch", "Eier",
    "Tofu", "Braune Linsen", "Rote Linsen", "Kichererbsen", "Kidneybohnen", "Schwarze Bohnen", "Weiße Bohnen",
    "Feta", "Mozzarella", "Ricotta", "Quark", "Skyr", "Joghurt", "Sojajoghurt",
}
SIDES = {
    "Baguette", "Weizentortilla", "Bulgur", "Couscous", "Eiernudeln", "Gnocchi", "Haferflocken", "Hirse",
    "Lasagneplatten", "Makkaroni", "Milchreis", "Penne", "Quinoa", "Reis", "Risottoreis", "Spaghetti",
    "Kartoffeln", "Süßkartoffeln", "Braune Linsen", "Rote Linsen",
}
VEGETABLE_PORTIONS = 2  # so viele verschiedene Gemüse- oder Obstsorten gelten als genug


def _names(recipe: dict) -> set[str]:
    return {i["name"] for i in recipe["ingredients"]}


def cheapness(recipe: dict) -> float:
    """1 = keine teure Zutat, 0.5 = eine, 0 = zwei oder mehr."""
    return max(0.0, 1 - len(_names(recipe) & EXPENSIVE) / 2)


def balance(recipe: dict) -> float:
    """1 = Gemüse/Obst, Eiweißquelle und Beilage sind dabei; je Drittel, das fehlt, weniger."""
    names = _names(recipe)
    vegetables = min(len(names & VEGETABLES_AND_FRUIT) / VEGETABLE_PORTIONS, 1)
    return round((vegetables + bool(names & PROTEIN) + bool(names & SIDES)) / 3, 4)


def goal_bonus(recipe: dict, goals: set[str]) -> float:
    """Zusätzliche Punkte für die Reihenfolge auf der Rezepte-Seite (siehe scoring.score_recipe)."""
    score = 0.0
    if CHEAPER in goals:
        score += GOAL_WEIGHT * cheapness(recipe)
    if BALANCED in goals:
        score += GOAL_WEIGHT * balance(recipe)
    return score


def goal_labels(recipe: dict, goals: set[str]) -> list[str]:
    """Hinweise für die Rezeptkarte, nur für gewählte Ziele, die das Rezept ganz erfüllt."""
    labels = []
    if CHEAPER in goals and cheapness(recipe) == 1:
        labels.append("Günstig")
    if BALANCED in goals and balance(recipe) == 1:
        labels.append("Ausgewogen")
    return labels
