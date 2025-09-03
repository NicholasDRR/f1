"""
Main FastAPI application for video game data analysis.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.api.v1 import api_router


logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the application lifecycle.
    """
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Loading dataset: {settings.dataset_path}")
    
    try:
        from app.repositories.game_repository import GameRepository
        repository = GameRepository()
        summary = repository.get_dataset_summary()
        logger.info(f"Dataset loaded successfully: {summary.total_games} games")
    except Exception as e:
        logger.error(f"Error loading dataset: {str(e)}")
        raise
    
    yield
    
    logger.info("Shutting down application")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    API for video game data analysis.
    
    This API allows querying statistics and rankings about game sales and reviews,
    offering endpoints to retrieve descriptive information and ordered lists.
    
    ## Features
    
    * **Dataset Overview**: General statistics about the dataset
    * **Rankings**: Ordered lists of games by sales, reviews, etc.
    * **Filters**: Search by platform, genre, publisher, year, etc.
    * **Statistics**: Analysis of franchises, platforms and genres
    * **Search**: Search games by name
    
    ## Usage Examples
    
    * `GET /api/v1/games/summary` - General dataset overview
    * `GET /api/v1/games/top?limit=20&sort_by=global_sales` - Top 20 best-selling games
    * `GET /api/v1/games/year/2010?limit=10` - Top 10 games from 2010
    * `GET /api/v1/games/franchise/Mario` - Mario franchise statistics
    * `GET /api/v1/games/search?q=Zelda` - Search games with "Zelda" in the name
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global handler for unhandled exceptions.
    """
    logger.error(f"Unhandled error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else "Internal error"
        }
    )


@app.get("/")
async def root():
    """
    API root endpoint.
    """
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """
    Application health check endpoint.
    """
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version
    }


app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
