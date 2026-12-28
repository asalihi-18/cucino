from fastapi import APIRouter, Depends
from supabase import Client

from app.auth import get_anon_client, get_current_user_id, get_user_client
from app.data import (
    load_pantry, load_profile, load_recipe, load_recipes, load_selections, load_swipes, load_use_soon,
)
from app.services.library import build_library
from app.services.recipe_detail import build_detail
from app.services.suggestions import build_suggestions

router = APIRouter()

CARD_FIELDS = "id,title,photo_url,cook_minutes,difficulty,diet_type,is_halal,taste,base_servings"


@router.get("")
def list_recipes():
    """Alle Rezepte ohne Bezug zum Profil (Karten-Daten). Für die App siehe /recipes/library."""
    return get_anon_client().table("recipe").select(CARD_FIELDS).order("id").execute().data


# Muss vor "/{recipe_id}" stehen, sonst hält FastAPI "library" für eine Rezept-ID.
@router.get("/library")
def library(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Bibliothek: alle Rezepte, die zu Ernährungsweise und Allergien passen, mit Mengenabgleich,
    "Gefällt mir" (rechts gewischt) und "bereits gekocht" für die Filter."""
    selected, ratings = load_selections(client, user_id)
    return build_library(
        load_recipes(client),
        load_profile(client, user_id),
        load_pantry(client, user_id),
        load_swipes(client, user_id),
        selected_ids=selected,
        ratings=ratings,
    )


# Muss vor "/{recipe_id}" stehen, sonst hält FastAPI "suggestions" für eine Rezept-ID.
@router.get("/suggestions")
def suggestions(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Startseite: alle Rezepte, die zum Profil passen, mit Mengenabgleich gegen den Vorrat.

    Zuerst sofort kochbare bzw. die mit den wenigsten fehlenden Zutaten, dabei zählen Swipes,
    Vorlieben und die Markierung "Bald verbrauchen" im Vorrat.
    """
    selected, ratings = load_selections(client, user_id)
    return build_suggestions(
        load_recipes(client),
        load_profile(client, user_id),
        load_pantry(client, user_id),
        load_swipes(client, user_id),
        selected_ids=selected,
        ratings=ratings,
        use_soon=load_use_soon(client, user_id),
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
