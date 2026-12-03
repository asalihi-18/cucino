from fastapi import APIRouter, Depends, HTTPException
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.schemas.profile import ProfileAnswers, ProfileOut
from app.services.profile import answers_from_row, group_ids, pref_rows

router = APIRouter()

PROFILE_SELECT = (
    "diet,household_size,max_cook_minutes,onboarding_done,"
    "user_allergen(allergen(name)),user_taste(taste),user_goal(goal),"
    "user_ingredient_pref(pref,ingredient(group_name))"
)

# Diese Tabellen werden beim Speichern komplett durch die neue Auswahl ersetzt.
ANSWER_TABLES = ("user_allergen", "user_taste", "user_goal", "user_ingredient_pref")


def _load(client: Client, user_id: str) -> ProfileOut:
    res = client.table("profiles").select(PROFILE_SELECT).eq("id", user_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Profil nicht gefunden")
    return ProfileOut(**answers_from_row(res.data[0]))


@router.get("", response_model=ProfileOut)
def get_profile(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Profil und Fragebogen-Antworten der angemeldeten Person."""
    return _load(client, user_id)


@router.put("", response_model=ProfileOut)
def save_profile(
    answers: ProfileAnswers,
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Fragebogen speichern (auch für spätere Änderungen im Profil) und onboarding_done = true setzen."""
    # Allergene: Namen -> IDs
    allergen_ids = []
    if answers.allergens:
        rows = client.table("allergen").select("id,name").in_("name", answers.allergens).execute().data
        by_name = {r["name"]: r["id"] for r in rows}
        unknown = [a for a in answers.allergens if a not in by_name]
        if unknown:
            raise HTTPException(status_code=422, detail=f"Unbekannte Allergene: {', '.join(unknown)}")
        allergen_ids = [by_name[a] for a in answers.allergens]

    # "Mag ich" / "Mag ich nicht": Gruppen -> alle Zutaten der Gruppe
    groups: dict[str, list[int]] = {}
    chosen = answers.likes + answers.dislikes
    if chosen:
        rows = client.table("ingredient").select("id,group_name").in_("group_name", chosen).execute().data
        groups = group_ids(rows)
        unknown = [g for g in chosen if g not in groups]
        if unknown:
            raise HTTPException(status_code=422, detail=f"Unbekannte Zutatengruppen: {', '.join(unknown)}")

    # Alte Auswahl entfernen, neue eintragen
    for table in ANSWER_TABLES:
        client.table(table).delete().eq("user_id", user_id).execute()

    inserts = {
        "user_allergen": [{"user_id": user_id, "allergen_id": i} for i in allergen_ids],
        "user_taste": [{"user_id": user_id, "taste": t} for t in answers.tastes],
        "user_goal": [{"user_id": user_id, "goal": g} for g in answers.goals],
        "user_ingredient_pref": pref_rows(user_id, groups, answers.likes, answers.dislikes),
    }
    for table, rows in inserts.items():
        if rows:
            client.table(table).insert(rows).execute()

    # Zum Schluss: Erst wenn alles gespeichert ist, gilt der Fragebogen als erledigt.
    client.table("profiles").update(
        {
            "diet": answers.diet,
            "household_size": answers.household_size,
            "max_cook_minutes": answers.max_cook_minutes,
            "onboarding_done": True,
        }
    ).eq("id", user_id).execute()

    return _load(client, user_id)
