from fastapi import APIRouter, HTTPException

router = APIRouter()

# TODO Phase 4:
#   GET  /swipe/next?count=10   zulässige Rezepte, die noch nicht gewischt wurden
#   POST /swipe                 { recipe_id, liked } in Tabelle swipe speichern


@router.get("/next")
def next_cards():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")
