from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Einstellungen aus der Datei backend/.env (siehe .env.example)."""

    supabase_url: str
    supabase_anon_key: str          # öffentlicher Schlüssel (publishable bzw. anon)
    supabase_service_key: str = ""  # geheimer Schlüssel, nur wenn das Backend ohne Nutzerrechte arbeiten muss
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
