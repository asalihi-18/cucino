from fastapi import APIRouter, HTTPException

from app.auth import get_anon_client

router = APIRouter()

CARD_FIELDS = "id,title,photo_url,cook_minutes,difficulty,diet_type,is_halal,taste,base_servings"


@router.get("")
def list_recipes():
    """Alle Rezepte (Karten-Daten). TODO Phase 3: nach Profil filtern (siehe services/filtering.py)."""
    return get_anon_client().table("recipe").select(CARD_FIELDS).order("id").execute().data


@router.get("/{recipe_id}")
def get_recipe(recipe_id: int):
    """Ein Rezept mit Zutaten und Schritten. TODO Phase 3: Mengen auf die Haushaltsgröße umrechnen."""
    res = (
        get_anon_client()
        .table("recipe")
        .select(f"{CARD_FIELDS},recipe_ingredient(amount,ingredient(id,name,unit,is_staple)),recipe_step(step_no,text)")
        .eq("id", recipe_id)
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")
    recipe = res.data[0]
    recipe["recipe_step"].sort(key=lambda s: s["step_no"])
    return recipe
