"""Zugriff auf Supabase.

Wichtig: Für Nutzerdaten (Profil, Vorrat, Einkauf ...) nutzt das Backend den Token der angemeldeten Person.
Dann greifen die Sicherheitsregeln (RLS) der Datenbank, und niemand kann fremde Daten sehen.
"""
from fastapi import Depends, Header, HTTPException
from supabase import Client, create_client

from app.config import get_settings


def get_anon_client() -> Client:
    """Client ohne Anmeldung. Reicht für Rezepte, Zutaten und Allergene (öffentlich lesbar)."""
    s = get_settings()
    return create_client(s.supabase_url, s.supabase_anon_key)


def get_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Nicht angemeldet")
    return authorization.split(" ", 1)[1]


def get_user_client(token: str = Depends(get_token)) -> Client:
    """Client, der im Namen der angemeldeten Person arbeitet (RLS gilt)."""
    client = get_anon_client()
    client.postgrest.auth(token)
    return client


def get_current_user_id(token: str = Depends(get_token)) -> str:
    try:
        user = get_anon_client().auth.get_user(token)
        return user.user.id
    except Exception:
        raise HTTPException(status_code=401, detail="Ungültiger Token")
