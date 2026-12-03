from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.services.swipe import pick_cards, recipe_facts

router = APIRouter()

RECIPE_SELECT = (
    "id,title,photo_url,cook_minutes,difficulty,diet_type,is_halal,taste,base_servings,"
    "recipe_ingredient(ingredient_id,ingredient(is_staple,ingredient_allergen(allergen_id)))"
)
PROFILE_SELECT = (
    "diet,household_size,max_cook_minutes,"
    "user_allergen(allergen_id),user_taste(taste),user_ingredient_pref(ingredient_id,pref)"
)
CARD_FIELDS = ("id", "title", "photo_url", "cook_minutes", "difficulty", "taste")


class SwipeIn(BaseModel):
    recipe_id: int
    liked: bool


def load_profile(client: Client, user_id: str) -> dict:
    res = client.table("profiles").select(PROFILE_SELECT).eq("id", user_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Profil nicht gefunden")
    p = res.data[0]
    prefs = p["user_ingredient_pref"]
    return {
        "diet": p["diet"],
        "household_size": p["household_size"],
        "max_cook_minutes": p["max_cook_minutes"],
        "allergen_ids": {a["allergen_id"] for a in p["user_allergen"]},
        "tastes": {t["taste"] for t in p["user_taste"]},
        "liked_ids": {x["ingredient_id"] for x in prefs if x["pref"] == "LIKE"},
        "disliked_ids": {x["ingredient_id"] for x in prefs if x["pref"] == "DISLIKE"},
    }


@router.get("/next")
def next_cards(
    count: int = Query(default=10, ge=1, le=30),
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Die nächsten Swipe-Karten: nur Rezepte, die zu Ernährungsweise, Allergien, "mag ich nicht" und
    Kochzeit passen und noch nicht gewischt wurden."""
    profile = load_profile(client, user_id)
    rows = client.table("swipe").select("recipe_id,liked").eq("user_id", user_id).execute().data
    swipes = {s["recipe_id"]: s["liked"] for s in rows}
    recipes = [recipe_facts(r) for r in client.table("recipe").select(RECIPE_SELECT).execute().data]

    cards = pick_cards(recipes, profile, swipes, count)
    return [{**{k: r[k] for k in CARD_FIELDS}, "servings": profile["household_size"]} for r in cards]


@router.post("")
def save_swipe(body: SwipeIn, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Swipe speichern. Wischt jemand dasselbe Rezept später erneut, zählt die neue Entscheidung."""
    client.table("swipe").upsert(
        {"user_id": user_id, "recipe_id": body.recipe_id, "liked": body.liked},
        on_conflict="user_id,recipe_id",
    ).execute()
    return {"recipe_id": body.recipe_id, "liked": body.liked}
