from fastapi import APIRouter, Depends, HTTPException
from supabase import Client

from app.auth import get_current_user_id, get_user_client

router = APIRouter()

# TODO Phase 7:
#   GET    /shopping                         Einkaufsliste (services/shopping_list.py)
#   PATCH  /shopping/{item_id}               abhaken
#   POST   /shopping/to-pantry               Gekauftes in den Vorrat legen
# Die Liste wird aus den ausgewählten Rezepten (recipe_selection, status SELECTED) berechnet,
# dadurch passt sie sich automatisch an, wenn sich die Auswahl ändert.


@router.get("")
def get_shopping_list():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")


@router.post("/selection/{recipe_id}")
def select_recipe(recipe_id: int, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Rezept für die Einkaufsliste auswählen ("Auswählen" auf der Rezepte-Seite). Doppelt auswählen schadet nicht."""
    open_rows = (
        client.table("recipe_selection").select("id")
        .eq("user_id", user_id).eq("recipe_id", recipe_id).eq("status", "SELECTED")
        .execute().data
    )
    if not open_rows:
        client.table("recipe_selection").insert({"user_id": user_id, "recipe_id": recipe_id}).execute()
    return {"recipe_id": recipe_id, "selected": True}


@router.delete("/selection/{recipe_id}")
def unselect_recipe(recipe_id: int, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Auswahl wieder entfernen. Bereits gekochte Rezepte (status COOKED) bleiben für die Bewertung erhalten."""
    (
        client.table("recipe_selection").delete()
        .eq("user_id", user_id).eq("recipe_id", recipe_id).eq("status", "SELECTED")
        .execute()
    )
    return {"recipe_id": recipe_id, "selected": False}
