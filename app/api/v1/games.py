"""
API endpoints for game operations.
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends

from app.models.game import Game, GameFilter, GameRanking, GameSummary
from app.services.game_service import GameService, SortBy

router = APIRouter(prefix="/games", tags=["games"])


def get_game_service() -> GameService:
    """Return a game service instance."""
    from app.repositories.game_repository import GameRepository
    repository = GameRepository()
    return GameService(repository)


@router.get("/summary", response_model=GameSummary)
async def get_dataset_summary(
    service: GameService = Depends(get_game_service)
) -> GameSummary:
    """
    Return a quick overview of the dataset.
    
    Includes:
    - Total titles
    - Period covered
    - Global sales summed
    - Average critic and user scores
    - Count of platforms, genres and publishers
    """
    return service.get_dataset_summary()


@router.get("/top", response_model=List[GameRanking])
async def get_top_games(
    limit: int = Query(10, ge=1, le=100, description="Number of games to return"),
    sort_by: SortBy = Query(SortBy.GLOBAL_SALES, description="Sorting criteria"),
    descending: bool = Query(True, description="Descending order"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    genre: Optional[str] = Query(None, description="Filter by genre"),
    publisher: Optional[str] = Query(None, description="Filter by publisher"),
    year_from: Optional[int] = Query(None, ge=1980, le=2020, description="Start year"),
    year_to: Optional[int] = Query(None, ge=1980, le=2020, description="End year"),
    min_sales: Optional[float] = Query(None, ge=0, description="Minimum sales (millions)"),
    min_critic_score: Optional[float] = Query(None, ge=0, le=100, description="Minimum critic score"),
    min_user_score: Optional[float] = Query(None, ge=0, le=10, description="Minimum user score"),
    service: GameService = Depends(get_game_service)
) -> List[GameRanking]:
    """
    Return ranking of top games with optional filters.
    
    Usage examples:
    - GET /games/top?limit=20&sort_by=global_sales
    - GET /games/top?platform=PS4&genre=Action&limit=5
    - GET /games/top?year_from=2010&year_to=2015&sort_by=critic_score
    """
    game_filter = GameFilter(
        platform=platform,
        genre=genre,
        publisher=publisher,
        year_from=year_from,
        year_to=year_to,
        min_sales=min_sales,
        min_critic_score=min_critic_score,
        min_user_score=min_user_score
    )
    
    return service.get_top_games(
        limit=limit,
        sort_by=sort_by,
        descending=descending,
        game_filter=game_filter
    )


@router.get("/year/{year}", response_model=List[GameRanking])
async def get_games_by_year(
    year: int,
    limit: int = Query(10, ge=1, le=100, description="Number of games to return"),
    service: GameService = Depends(get_game_service)
) -> List[GameRanking]:
    """
    Return the best-selling games from a specific year.
    
    Example: GET /games/year/2010?limit=20
    """
    if year < 1980 or year > 2020:
        raise HTTPException(
            status_code=400,
            detail="Year must be between 1980 and 2020"
        )
    
    return service.get_games_by_year(year=year, limit=limit)


@router.get("/franchise/{franchise_name}")
async def get_franchise_stats(
    franchise_name: str,
    service: GameService = Depends(get_game_service)
) -> dict:
    """
    Return statistics for a specific franchise.
    
    Example: GET /games/franchise/Mario
    """
    return service.get_franchise_stats(franchise_name)


@router.get("/platform/{platform}")
async def get_platform_stats(
    platform: str,
    service: GameService = Depends(get_game_service)
) -> dict:
    """
    Return statistics for a specific platform.
    
    Example: GET /games/platform/PS4
    """
    return service.get_platform_stats(platform)


@router.get("/genre/{genre}")
async def get_genre_stats(
    genre: str,
    service: GameService = Depends(get_game_service)
) -> dict:
    """
    Return statistics for a specific genre.
    
    Example: GET /games/genre/Action
    """
    return service.get_genre_stats(genre)


@router.get("/search", response_model=List[Game])
async def search_games(
    q: str = Query(..., min_length=2, description="Search term"),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    service: GameService = Depends(get_game_service)
) -> List[Game]:
    """
    Search games by name.
    
    Example: GET /games/search?q=Mario&limit=10
    """
    return service.search_games(query=q, limit=limit)


@router.get("/details/{name}", response_model=Game)
async def get_game_details(
    name: str,
    service: GameService = Depends(get_game_service)
) -> Game:
    """
    Return details of a specific game.
    
    Example: GET /games/details/Wii Sports
    """
    game = service.get_game_details(name)
    if not game:
        raise HTTPException(
            status_code=404,
            detail=f"Game '{name}' not found"
        )
    return game


@router.get("/filters")
async def get_available_filters(
    service: GameService = Depends(get_game_service)
) -> dict:
    """
    Return unique values available for filters.
    
    Useful for building dynamic filter interfaces.
    """
    return service.get_available_filters()



