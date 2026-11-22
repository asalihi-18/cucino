from fastapi import APIRouter, HTTPException

router = APIRouter()

# TODO Phase 5:
#   GET /pantry                          Vorrat der angemeldeten Person
#   PUT /pantry/{ingredient_id}          Menge setzen; Menge 0 entfernt den Eintrag
#   PUT /pantry/staples                  Schalter "Grundzutaten immer da" (profiles.staples_always_available)


@router.get("")
def get_pantry():
    raise HTTPException(status_code=501, detail="Noch nicht umgesetzt")
