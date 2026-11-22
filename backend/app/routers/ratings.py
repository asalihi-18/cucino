from fastapi import APIRouter, HTTPException

router = APIRouter()

# TODO Phase 8:
#   POST /ratings   { recipe_id, rating: TASTY | TOO_COMPLEX | BORING | NEVER_AGAIN }
#                   recipe_selection auf COOKED setzen, rating und cooked_at speichern.
#                   Der Vorrat wird dabei NICHT automatisch verändert.


@router.post("")
def rate_recipe():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")
