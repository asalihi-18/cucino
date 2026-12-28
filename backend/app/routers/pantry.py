from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.data import load_pantry, load_profile, load_recipe, load_use_soon
from app.services.pantry import MAX_AMOUNT, cooked_changes, group_catalog

router = APIRouter()


class AmountIn(BaseModel):
    amount: float = Field(ge=0, le=MAX_AMOUNT)  # 0 = aufgebraucht, Eintrag wird entfernt


class StaplesIn(BaseModel):
    enabled: bool


class UseSoonIn(BaseModel):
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
        "categories": group_catalog(
            categories, ingredients, load_pantry(client, user_id), load_use_soon(client, user_id)
        ),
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
    """Menge setzen (in der festen Einheit der Zutat). Menge 0 entfernt das Lebensmittel aus dem Vorrat,
    damit ist auch die Markierung "Bald verbrauchen" weg. Sonst bleibt die Markierung erhalten."""
    if body.amount == 0:
        client.table("pantry_item").delete().eq("user_id", user_id).eq("ingredient_id", ingredient_id).execute()
    else:
        client.table("pantry_item").upsert(
            {"user_id": user_id, "ingredient_id": ingredient_id, "amount": body.amount,
             "updated_at": datetime.now(timezone.utc).isoformat()},
            on_conflict="user_id,ingredient_id",
        ).execute()
    return {"ingredient_id": ingredient_id, "amount": body.amount}


@router.put("/{ingredient_id}/use-soon")
def set_use_soon(
    ingredient_id: int,
    body: UseSoonIn,
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Markierung "Bald verbrauchen" setzen oder entfernen. Geht nur für Lebensmittel, die im Vorrat sind."""
    res = (
        client.table("pantry_item").update({"use_soon": body.enabled})
        .eq("user_id", user_id).eq("ingredient_id", ingredient_id).execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Lebensmittel ist nicht im Vorrat")
    return {"ingredient_id": ingredient_id, "use_soon": body.enabled}


def _cooked_changes(client: Client, user_id: str, recipe_id: int) -> list[dict]:
    return cooked_changes(
        load_recipe(client, recipe_id),
        load_profile(client, user_id),
        load_pantry(client, user_id),
        load_use_soon(client, user_id),
    )


@router.get("/cooked/{recipe_id}")
def preview_cooked(recipe_id: int, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Vorschau für "Vom Vorrat abziehen": welche Mengen sich ändern würden. Verändert nichts."""
    return {"changes": _cooked_changes(client, user_id, recipe_id)}


@router.post("/cooked/{recipe_id}")
def subtract_cooked(recipe_id: int, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Button "Vom Vorrat abziehen" nach dem Kochen: verbrauchte Mengen abziehen, Aufgebrauchtes entfernen.

    Passiert nur auf Knopfdruck, nie automatisch. War das Gericht ausgewählt, endet die Auswahl: Sonst stünden die
    gerade verbrauchten Zutaten sofort wieder auf der Einkaufsliste. Zum Rückgängigmachen enthält die Antwort die
    alten Mengen und ob das Gericht ausgewählt war.
    """
    changes = _cooked_changes(client, user_id, recipe_id)
    left = [c for c in changes if c["after"] > 0]
    used_up = [c["id"] for c in changes if c["after"] == 0]
    if left:
        now = datetime.now(timezone.utc).isoformat()
        client.table("pantry_item").upsert(
            [{"user_id": user_id, "ingredient_id": c["id"], "amount": c["after"], "updated_at": now} for c in left],
            on_conflict="user_id,ingredient_id",
        ).execute()
    if used_up:
        client.table("pantry_item").delete().eq("user_id", user_id).in_("ingredient_id", used_up).execute()
    deselected = (
        client.table("recipe_selection").delete()
        .eq("user_id", user_id).eq("recipe_id", recipe_id).eq("status", "SELECTED").execute().data
    )
    return {"changes": changes, "was_selected": bool(deselected)}
