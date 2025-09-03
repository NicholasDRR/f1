"""
Main API v1 router.
"""
from fastapi import APIRouter

from app.api.v1.games import router as games_router
from app.api.v1.ai_integration import router as ai_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(games_router)
api_router.include_router(ai_router)
