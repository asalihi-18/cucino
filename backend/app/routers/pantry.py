from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.data import load_pantry
from app.services.pantry import MAX_AMOUNT, group_catalog

router = APIRouter()


class AmountIn(BaseModel):
    amount: float = Field(ge=0, le=MAX_AMOUNT)  # 0 = aufgebraucht, Eintrag wird entfernt


class StaplesIn(BaseModel):
    enabled: bool


@router.get("")
def get_pantry(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Alle Lebensmittel nach Kategorien mit der Menge im Vorrat (0 = nicht im Vorrat)
    und dem Schalter "Grundzutaten immer da"."""
    profile = client.table("profiles").select("staples_always_available").eq("id", user_id).execute().data
    if not profile:
        raise HTTPException(status_code=404, detail="Profil nicht gefunden")
    categories = client.table("category").select("id,name").order("id").execute().data
    ingredients = client.table("ingredient").select("id,name,unit,is_staple,category_id").execute().data
    return {
        "staples_always_available": profile[0]["staples_always_available"],
        "categories": group_catalog(categories, ingredients, load_pantry(client, user_id)),
    }


# Muss vor "/{ingredient_id}" stehen, sonst hält FastAPI "staples" für eine Zutaten-ID.
@router.put("/staples")
def set_staples(body: StaplesIn, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Schalter "Grundzutaten immer da" (Salz, Öl, Mehl, Zucker, Pfeffer)."""
    client.table("profiles").update({"staples_always_available": body.enabled}).eq("id", user_id).execute()
    return {"staples_always_available": body.enabled}


@router.put("/{ingredient_id}")
def set_amount(
    ingredient_id: int,
    body: AmountIn,
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Menge setzen (in der festen Einheit der Zutat). Menge 0 entfernt das Lebensmittel aus dem Vorrat."""
    if body.amount == 0:
        client.table("pantry_item").delete().eq("user_id", user_id).eq("ingredient_id", ingredient_id).execute()
    else:
        client.table("pantry_item").upsert(
            {"user_id": user_id, "ingredient_id": ingredient_id, "amount": body.amount,
             "updated_at": datetime.now(timezone.utc).isoformat()},
            on_conflict="user_id,ingredient_id",
        ).execute()
    return {"ingredient_id": ingredient_id, "amount": body.amount}
