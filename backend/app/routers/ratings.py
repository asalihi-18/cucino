from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from supabase import Client

from app.auth import get_current_user_id, get_user_client

router = APIRouter()


class RatingIn(BaseModel):
    recipe_id: int
    rating: Literal["TASTY", "TOO_COMPLEX", "BORING", "NEVER_AGAIN"]


@router.post("")
def rate_recipe(body: RatingIn, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """"Gericht gekocht" mit Bewertung speichern (Wirkung siehe services/ratings.py).

    War das Rezept ausgewählt, wird diese Auswahl zu "gekocht" (es verschwindet damit aus der Einkaufsliste).
    Sonst entsteht ein neuer Eintrag. Mehrmals kochen ist möglich, es zählt die neueste Bewertung.
    Der Vorrat wird dabei NICHT verändert. Dafür gibt es den Button "Vom Vorrat abziehen" (POST /pantry/cooked/{id}).
    """
    cooked = {"status": "COOKED", "rating": body.rating, "cooked_at": datetime.now(timezone.utc).isoformat()}
    open_rows = (
        client.table("recipe_selection").select("id")
        .eq("user_id", user_id).eq("recipe_id", body.recipe_id).eq("status", "SELECTED")
        .execute().data
    )
    if open_rows:
        client.table("recipe_selection").update(cooked).eq("id", open_rows[0]["id"]).execute()
    else:
        client.table("recipe_selection").insert({"user_id": user_id, "recipe_id": body.recipe_id, **cooked}).execute()
    return {"recipe_id": body.recipe_id, "rating": body.rating}
