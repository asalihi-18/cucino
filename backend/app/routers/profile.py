from fastapi import APIRouter, HTTPException

router = APIRouter()

# TODO Phase 2 (Fragebogen) und Phase 9 (Profil ändern):
#   GET  /profile      Profil + Allergene, Geschmack, Ziele, Vorlieben der angemeldeten Person
#   PUT  /profile      Fragebogen speichern (profiles, user_allergen, user_taste, user_goal, user_ingredient_pref)
#                      und onboarding_done = true setzen
# Fragebogen-Chips wie "Pasta" oder "Käse" stehen in ingredient.group_name:
# Für jede Zutat der Gruppe einen Eintrag in user_ingredient_pref anlegen.


@router.get("")
def get_profile():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")
