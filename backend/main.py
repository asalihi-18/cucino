"""Meal Companion – Backend (FastAPI).

Aktueller Umfang: Anmeldung prüfen und Profil liefern.
Die Anmeldung selbst (Registrieren/Login) läuft im Frontend direkt über Supabase Auth.
Das Backend bekommt den Access-Token der Nutzerin und arbeitet damit weiter:
Supabase prüft den Token, und die RLS-Regeln stellen sicher, dass nur eigene Daten sichtbar sind.
"""
import os

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_ANON_KEY = os.environ["SUPABASE_ANON_KEY"]
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]

app = FastAPI(title="Meal Companion API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer = HTTPBearer(auto_error=False)


def supabase_headers(token: str) -> dict:
    """apikey = öffentlicher Schlüssel, Authorization = Token der angemeldeten Nutzerin."""
    return {"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {token}"}


async def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    """Prüft den Token bei Supabase Auth und gibt id, E-Mail und Token zurück."""
    if creds is None:
        raise HTTPException(status_code=401, detail="Nicht angemeldet.")
    token = creds.credentials
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{SUPABASE_URL}/auth/v1/user", headers=supabase_headers(token))
    if r.status_code != 200:
        raise HTTPException(status_code=401, detail="Sitzung ungültig oder abgelaufen.")
    user = r.json()
    return {"id": user["id"], "email": user.get("email"), "token": token}


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/me")
async def me(user: dict = Depends(current_user)):
    """Gibt die angemeldete Nutzerin samt Profil (Tabelle `profiles`) zurück."""
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{SUPABASE_URL}/rest/v1/profiles",
            params={"select": "*", "id": f"eq.{user['id']}"},
            headers=supabase_headers(user["token"]),
        )
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Profil konnte nicht geladen werden.")
    rows = r.json()
    if not rows:
        raise HTTPException(status_code=404, detail="Kein Profil gefunden.")
    return {"id": user["id"], "email": user["email"], "profile": rows[0]}
