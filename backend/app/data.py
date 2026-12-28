"""Gemeinsames Laden aus Supabase für Swipe, Rezepte-Seite und später Bibliothek.

So verwenden alle Seiten dieselben Daten und damit dieselben Filterregeln.
Der Client ist der Client der angemeldeten Person (RLS gilt), siehe auth.get_user_client.
"""
from fastapi import HTTPException
from supabase import Client

from app.services.ratings import latest_ratings
from app.services.swipe import recipe_facts

RECIPE_SELECT = (
    "id,title,photo_url,cook_minutes,difficulty,diet_type,is_halal,taste,base_servings,"
    "recipe_ingredient(ingredient_id,amount,ingredient(name,unit,is_staple,ingredient_allergen(allergen_id)))"
)
PROFILE_SELECT = (
    "diet,household_size,max_cook_minutes,staples_always_available,"
    "user_allergen(allergen_id),user_taste(taste),user_goal(goal),user_ingredient_pref(ingredient_id,pref)"
)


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
        "staples_always_available": p["staples_always_available"],
        "allergen_ids": {a["allergen_id"] for a in p["user_allergen"]},
        "tastes": {t["taste"] for t in p["user_taste"]},
        "goals": {g["goal"] for g in p["user_goal"]},
        "liked_ids": {x["ingredient_id"] for x in prefs if x["pref"] == "LIKE"},
        "disliked_ids": {x["ingredient_id"] for x in prefs if x["pref"] == "DISLIKE"},
    }


def load_recipes(client: Client) -> list[dict]:
    return [recipe_facts(r) for r in client.table("recipe").select(RECIPE_SELECT).execute().data]


def load_recipe(client: Client, recipe_id: int) -> dict:
    """Ein Rezept mit Zutaten und Zubereitungsschritten (für das Rezeptdetail)."""
    res = client.table("recipe").select(f"{RECIPE_SELECT},recipe_step(step_no,text)").eq("id", recipe_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")
    return recipe_facts(res.data[0])


def load_swipes(client: Client, user_id: str) -> dict[int, bool]:
    rows = client.table("swipe").select("recipe_id,liked").eq("user_id", user_id).execute().data
    return {s["recipe_id"]: s["liked"] for s in rows}


def load_pantry(client: Client, user_id: str) -> dict[int, float]:
    rows = client.table("pantry_item").select("ingredient_id,amount").eq("user_id", user_id).execute().data
    return {r["ingredient_id"]: float(r["amount"]) for r in rows}


def load_use_soon(client: Client, user_id: str) -> set[int]:
    """Zutaten im Vorrat, die als "Bald verbrauchen" markiert sind."""
    rows = (
        client.table("pantry_item").select("ingredient_id")
        .eq("user_id", user_id).eq("use_soon", True).execute().data
    )
    return {r["ingredient_id"] for r in rows}


def load_selections(client: Client, user_id: str) -> tuple[set[int], dict[int, str]]:
    """(gerade ausgewählte Rezepte, {recipe_id: neueste Bewertung nach dem Kochen})"""
    rows = (
        client.table("recipe_selection").select("recipe_id,status,rating,cooked_at")
        .eq("user_id", user_id).execute().data
    )
    selected = {r["recipe_id"] for r in rows if r["status"] == "SELECTED"}
    return selected, latest_ratings(rows)
