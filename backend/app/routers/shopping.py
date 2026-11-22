from fastapi import APIRouter, HTTPException

router = APIRouter()

# TODO Phase 7:
#   POST   /shopping/selection/{recipe_id}   Rezept auswählen (recipe_selection, status SELECTED) und Liste neu berechnen
#   DELETE /shopping/selection/{recipe_id}   Auswahl entfernen und Liste neu berechnen
#   GET    /shopping                         Einkaufsliste (services/shopping_list.py)
#   PATCH  /shopping/{item_id}               abhaken
#   POST   /shopping/to-pantry               Gekauftes in den Vorrat legen


@router.get("")
def get_shopping_list():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")
