"""Konto löschen.

Das Konto (auth.users) kann nur mit dem geheimen Schlüssel (service_role bzw. secret) gelöscht werden.
Dieser Schlüssel bleibt deshalb im Backend (backend/.env) und kommt nie ins Frontend.
Alle Daten der Person (Profil, Vorlieben, Vorrat, Auswahl, Einkauf, Swipes) hängen per
"on delete cascade" am Konto und werden mit gelöscht (siehe database/01_schema.sql).
"""
from fastapi import APIRouter, Depends, HTTPException
from supabase import create_client

from app.auth import get_current_user_id
from app.config import get_settings

router = APIRouter()


@router.delete("")
def delete_account(user_id: str = Depends(get_current_user_id)):
    """Löscht das Konto der angemeldeten Person endgültig. Wer es ist, prüft get_current_user_id über den Token."""
    s = get_settings()
    if not s.supabase_service_key:
        raise HTTPException(status_code=503, detail="Konto löschen ist noch nicht eingerichtet (SUPABASE_SERVICE_KEY fehlt im Backend).")
    admin = create_client(s.supabase_url, s.supabase_service_key)
    try:
        admin.auth.admin.delete_user(user_id)
    except Exception:
        raise HTTPException(status_code=502, detail="Das Konto konnte nicht gelöscht werden. Bitte versuche es noch einmal.")
    return {"deleted": True}
