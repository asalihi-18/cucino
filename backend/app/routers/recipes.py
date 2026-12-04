from fastapi import APIRouter, Depends
from supabase import Client

from app.auth import get_anon_client, get_current_user_id, get_user_client
from app.data import load_pantry, load_profile, load_recipe, load_recipes, load_selections, load_swipes
from app.services.recipe_detail import build_detail
from app.services.suggestions import build_suggestions

router = APIRouter()

CARD_FIELDS = "id,title,photo_url,cook_minutes,difficulty,diet_type,is_halal,taste,base_servings"


@router.get("")
def list_recipes():
    """Alle Rezepte (Karten-Daten). TODO Phase 9: Bibliothek mit Filter nach Profil (siehe services/filtering.py)."""
    return get_anon_client().table("recipe").select(CARD_FIELDS).order("id").execute().data


# Muss vor "/{recipe_id}" stehen, sonst hält FastAPI "suggestions" für eine Rezept-ID.
@router.get("/suggestions")
def suggestions(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Startseite: alle Rezepte, die zum Profil passen, mit Mengenabgleich gegen den Vorrat.

    Zuerst sofort kochbare bzw. die mit den wenigsten fehlenden Zutaten, dabei zählen Swipes und Vorlieben.
    """
    selected, never_again = load_selections(client, user_id)
    return build_suggestions(
        load_recipes(client),
        load_profile(client, user_id),
        load_pantry(client, user_id),
        load_swipes(client, user_id),
        selected_ids=selected,
        never_again_ids=never_again,
    )


@router.get("/{recipe_id}")
def get_recipe(recipe_id: int, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Rezeptdetail: Foto, Kochzeit, Schwierigkeit, Zutaten für die Haushaltsgröße mit Status je Zutat
    (Bedarf und Vorrat) und nummerierte Schritte."""
    selected, _ = load_selections(client, user_id)
    return build_detail(
        load_recipe(client, recipe_id),
        load_profile(client, user_id),
        load_pantry(client, user_id),
        selected=recipe_id in selected,
    )
