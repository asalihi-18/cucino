"""Mengenabgleich: Reicht der Vorrat für ein Rezept? (Kernfeature, siehe Konzept "Besonderheit")"""
from dataclasses import dataclass, field

ENOUGH = "ausreichend"
PARTIAL = "teilweise"
MISSING = "fehlt"


def scale_amount(amount: float, base_servings: int, household_size: int) -> float:
    """Rezeptmenge (gilt für base_servings Portionen) auf die Haushaltsgröße umrechnen."""
    return round(amount / base_servings * household_size, 2)


@dataclass
class IngredientStatus:
    ingredient_id: int
    name: str
    unit: str
    need: float
    have: float
    status: str          # ausreichend | teilweise | fehlt
    missing: float       # 0, wenn ausreichend


@dataclass
class RecipeMatch:
    items: list[IngredientStatus] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.items)

    @property
    def sufficient(self) -> int:
        return sum(1 for i in self.items if i.status == ENOUGH)

    @property
    def missing_count(self) -> int:
        return self.total - self.sufficient

    @property
    def cookable(self) -> bool:
        """Sofort kochbar: alle Zutaten ausreichend vorhanden."""
        return self.missing_count == 0


def compare(need: float, have: float) -> tuple[str, float]:
    """Gibt (Status, fehlende Menge) zurück. Beispiel: need 300, have 250 -> ("teilweise", 50)."""
    if have >= need:
        return ENOUGH, 0.0
    if have <= 0:
        return MISSING, round(need, 2)
    return PARTIAL, round(need - have, 2)


def match_recipe(
    ingredients: list[dict],
    pantry: dict[int, float],
    *,
    base_servings: int,
    household_size: int,
    staples_always_available: bool = True,
) -> RecipeMatch:
    """Vergleicht alle Zutaten eines Rezepts mit dem Vorrat.

    ingredients: [{"ingredient_id", "name", "unit", "amount", "is_staple"}, ...]
    pantry:      {ingredient_id: Menge}
    Grundzutaten (is_staple) zählen als vorhanden, wenn staples_always_available gesetzt ist.
    """
    result = RecipeMatch()
    for ing in ingredients:
        need = scale_amount(ing["amount"], base_servings, household_size)
        if ing.get("is_staple") and staples_always_available:
            have, status, missing = need, ENOUGH, 0.0
        else:
            have = pantry.get(ing["ingredient_id"], 0.0)
            status, missing = compare(need, have)
        result.items.append(
            IngredientStatus(ing["ingredient_id"], ing["name"], ing["unit"], need, have, status, missing)
        )
    return result
