from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from supabase import Client

from app.auth import get_current_user_id, get_user_client
from app.data import load_pantry, load_profile
from app.services.matching import scale_amount
from app.services.shopping_list import build_shopping_list, group_by_section, plan_sync, section_for

router = APIRouter()

# Ausgewählte Rezepte mit Zutaten und der Kategorie jeder Zutat (für die Supermarktabteilung)
SELECTION_SELECT = (
    "id,recipe_id,"
    "recipe(title,base_servings,recipe_ingredient(ingredient_id,amount,ingredient(name,unit,is_staple,category(name))))"
)


class CheckedIn(BaseModel):
    checked: bool


@router.get("")
def get_shopping_list(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Einkaufsliste (Feature 4): nur die fehlenden Mengen der ausgewählten Gerichte, nach Abteilungen sortiert.

    Die Liste wird bei jedem Aufruf neu berechnet (services/shopping_list.py), dadurch passt sie sich automatisch an,
    wenn sich Auswahl, Vorrat oder Haushaltsgröße ändern. Die Tabelle shopping_item merkt sich nur die Haken.
    """
    profile = load_profile(client, user_id)
    pantry = load_pantry(client, user_id)
    rows = (
        client.table("recipe_selection").select(SELECTION_SELECT)
        .eq("user_id", user_id).eq("status", "SELECTED").order("selected_at")
        .execute().data
    )

    # Bedarf je Auswahl (für die Haushaltsgröße umgerechnet) und Angaben zu den Zutaten
    needs: dict[int, dict[int, float]] = {}
    info: dict[int, dict] = {}
    titles: dict[int, str] = {}
    for s in rows:
        recipe = s["recipe"]
        titles[s["id"]] = recipe["title"]
        need = {}
        for ri in recipe["recipe_ingredient"]:
            ing = ri["ingredient"]
            need[ri["ingredient_id"]] = scale_amount(float(ri["amount"]), recipe["base_servings"], profile["household_size"])
            info[ri["ingredient_id"]] = {
                "name": ing["name"],
                "unit": ing["unit"],
                "is_staple": ing["is_staple"],
                "section": section_for((ing.get("category") or {}).get("name")),
            }
        needs[s["id"]] = need

    staple_ids = {i for i, v in info.items() if v["is_staple"]}
    computed = build_shopping_list(needs, pantry, staple_ids, profile["staples_always_available"])

    # Tabelle shopping_item an die berechnete Liste angleichen
    existing_rows = (
        client.table("shopping_item").select("id,ingredient_id,amount_missing,checked").eq("user_id", user_id).execute().data
    )
    existing = {r["ingredient_id"]: r for r in existing_rows}
    plan = plan_sync(existing, computed)

    if plan["delete"]:
        client.table("shopping_item").delete().in_("id", plan["delete"]).execute()
    for item_id, changes in plan["update"].items():
        client.table("shopping_item").update(changes).eq("id", item_id).execute()

    item_ids = {ing: r["id"] for ing, r in existing.items() if ing in computed}
    checked = {ing: (False if r["id"] in plan["update"] else r["checked"]) for ing, r in existing.items() if ing in computed}
    if plan["insert"]:
        new_rows = [
            {"user_id": user_id, "ingredient_id": ing, "amount_missing": computed[ing]["missing"], "checked": False}
            for ing in plan["insert"]
        ]
        # upsert statt insert: Ruft die Seite zweimal gleichzeitig auf, gibt es keinen Fehler wegen doppelter Einträge.
        for r in client.table("shopping_item").upsert(new_rows, on_conflict="user_id,ingredient_id").execute().data:
            item_ids[r["ingredient_id"]] = r["id"]
            checked[r["ingredient_id"]] = r["checked"]

    # Woher kommt die Menge (welches Gericht)? In shopping_item_source ablegen.
    if item_ids:
        client.table("shopping_item_source").delete().in_("shopping_item_id", list(item_ids.values())).execute()
        sources = [
            {"shopping_item_id": item_ids[ing], "selection_id": selection_id, "amount": amount}
            for ing, c in computed.items()
            for selection_id, amount in c["sources"].items()
        ]
        if sources:
            client.table("shopping_item_source").upsert(sources, on_conflict="shopping_item_id,selection_id").execute()

    items = [
        {
            "id": item_ids[ing],
            "ingredient_id": ing,
            "name": info[ing]["name"],
            "unit": info[ing]["unit"],
            "amount_missing": c["missing"],
            "checked": checked.get(ing, False),
            "section": info[ing]["section"],
            "recipes": sorted(titles[selection_id] for selection_id in c["sources"]),
        }
        for ing, c in computed.items()
    ]
    return {
        "selected": [{"recipe_id": s["recipe_id"], "title": titles[s["id"]]} for s in rows],
        "total": len(items),
        "done": sum(1 for i in items if i["checked"]),
        "sections": group_by_section(items),
    }


@router.patch("/{item_id}")
def check_item(
    item_id: int,
    body: CheckedIn,
    client: Client = Depends(get_user_client),
    user_id: str = Depends(get_current_user_id),
):
    """Artikel abhaken oder den Haken wieder entfernen."""
    res = client.table("shopping_item").update({"checked": body.checked}).eq("id", item_id).eq("user_id", user_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Eintrag nicht gefunden")
    return {"id": item_id, "checked": body.checked}


@router.post("/to-pantry")
def to_pantry(client: Client = Depends(get_user_client), user_id: str = Depends(get_current_user_id)):
    """Alle abgehakten Artikel mit ihrer Menge zum Vorrat addieren. Danach stehen sie nicht mehr auf der Liste."""
    rows = (
        client.table("shopping_item").select("id,ingredient_id,amount_missing")
        .eq("user_id", user_id).eq("checked", True).execute().data
    )
    if not rows:
        return {"moved": 0}
    pantry = load_pantry(client, user_id)
    now = datetime.now(timezone.utc).isoformat()
    client.table("pantry_item").upsert(
        [
            {
                "user_id": user_id,
                "ingredient_id": r["ingredient_id"],
                "amount": round(pantry.get(r["ingredient_id"], 0.0) + float(r["amount_missing"]), 2),
                "updated_at": now,
            }
            for r in rows
        ],
        on_conflict="user_id,ingredient_id",
    ).execute()
    client.table("shopping_item").delete().in_("id", [r["id"] for r in rows]).execute()
    return {"moved": len(rows)}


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
