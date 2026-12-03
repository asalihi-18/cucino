"""Daten des Profil-Fragebogens (Feature 2). Die erlaubten Werte entsprechen den Enums in database/01_schema.sql."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

Diet = Literal["alles", "vegetarisch", "vegan", "halal"]
Taste = Literal["herzhaft", "süß", "würzig", "frisch", "mild"]
Goal = Literal["günstiger", "ausgewogen", "weniger wegwerfen"]


class ProfileAnswers(BaseModel):
    """Antworten aus dem Fragebogen.

    allergens: Namen aus der Tabelle allergen, z. B. "Nüsse"
    likes / dislikes: Gruppen aus ingredient.group_name, z. B. "Pasta", "Pilze"
    max_cook_minutes: None heißt "60+ min", also keine Obergrenze
    """

    diet: Diet = "alles"
    household_size: int = Field(default=2, ge=1, le=12)
    max_cook_minutes: int | None = Field(default=None, gt=0)
    allergens: list[str] = []
    likes: list[str] = []
    dislikes: list[str] = []
    tastes: list[Taste] = []
    goals: list[Goal] = []

    @field_validator("allergens", "likes", "dislikes", "tastes", "goals")
    @classmethod
    def ohne_doppelte(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(values))

    @model_validator(mode="after")
    def mag_und_mag_nicht_getrennt(self):
        both = set(self.likes) & set(self.dislikes)
        if both:
            raise ValueError(f"Gleichzeitig gemocht und nicht gemocht: {', '.join(sorted(both))}")
        return self


class ProfileOut(ProfileAnswers):
    onboarding_done: bool = False
