from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.data import load_profile, load_recipes, load_selections, load_swipes
from app.services.ratings import blocked_ids
from app.services.swipe import pick_cards

router = APIRouter()

CARD_FIELDS = ("id", "title", "photo_url", "cook_minutes", "difficulty", "taste")


class SwipeIn(BaseModel):
    recipe_id: int
    liked: bool


@router.get("/next")
def next_cards(
    count: int = Query(default=10, ge=1, le=30),
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Die nächsten Swipe-Karten: nur Rezepte, die zu Ernährungsweise, Allergien, "mag ich nicht" und
    Kochzeit passen, noch nicht gewischt wurden und nicht "Nicht nochmal" (oder sehr ähnlich dazu) sind."""
    profile = load_profile(client, user_id)
    recipes = load_recipes(client)
    _, ratings = load_selections(client, user_id)
    cards = pick_cards(recipes, profile, load_swipes(client, user_id), count, blocked=blocked_ids(recipes, ratings))
    return [{**{k: r[k] for k in CARD_FIELDS}, "servings": profile["household_size"]} for r in cards]


@router.post("")
def save_swipe(body: SwipeIn, client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Swipe speichern. Wischt jemand dasselbe Rezept später erneut, zählt die neue Entscheidung."""
    client.table("swipe").upsert(
        {"user_id": user_id, "recipe_id": body.recipe_id, "liked": body.liked},
        on_conflict="user_id,recipe_id",
    ).execute()
    return {"recipe_id": body.recipe_id, "liked": body.liked}
