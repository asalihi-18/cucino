from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import account, pantry, profile, ratings, recipes, shopping, swipe

app = FastAPI(title="Meal Companion API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[get_settings().frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes.router, prefix="/recipes", tags=["Rezepte"])
app.include_router(profile.router, prefix="/profile", tags=["Profil"])
app.include_router(swipe.router, prefix="/swipe", tags=["Swipe"])
app.include_router(pantry.router, prefix="/pantry", tags=["Vorrat"])
app.include_router(shopping.router, prefix="/shopping", tags=["Einkauf"])
app.include_router(ratings.router, prefix="/ratings", tags=["Bewertung"])
app.include_router(account.router, prefix="/account", tags=["Konto"])


@app.get("/health")
def health():
    return {"status": "ok"}
