"""
Business services for games.
"""
from typing import List, Optional
from enum import Enum

from app.models.game import Game, GameFilter, GameRanking, GameSummary
from app.repositories.game_repository import GameRepository


class SortBy(str, Enum):
    """Enum for sorting types."""
    GLOBAL_SALES = "global_sales"
    NA_SALES = "na_sales"
    EU_SALES = "eu_sales"
    JP_SALES = "jp_sales"
    CRITIC_SCORE = "critic_score"
    USER_SCORE = "user_score"
    YEAR = "year_of_release"
    NAME = "name"


class GameService:
    """Business service for game operations."""
    
    def __init__(self, repository: GameRepository):
        """Initialize the service with the repository."""
        self.repository = repository
    
    def get_dataset_summary(self) -> GameSummary:
        """Return dataset summary statistics."""
        return self.repository.get_dataset_summary()
    
    def get_top_games(
        self,
        limit: int = 10,
        sort_by: SortBy = SortBy.GLOBAL_SALES,
        descending: bool = True,
        game_filter: Optional[GameFilter] = None
    ) -> List[GameRanking]:
        """
        Return top games based on specified criteria.
        
        Args:
            limit: Number of games to return
            sort_by: Sorting criteria
            descending: Sort in descending order
            game_filter: Optional filter to apply
            
        Returns:
            List of GameRanking objects
        """
        if game_filter:
            games = self.repository.get_games_by_filter(game_filter)
        else:
            games = self.repository.get_all_games()
        
        reverse = descending
        if sort_by == SortBy.GLOBAL_SALES:
            games.sort(key=lambda x: x.global_sales or 0, reverse=reverse)
        elif sort_by == SortBy.NA_SALES:
            games.sort(key=lambda x: x.na_sales or 0, reverse=reverse)
        elif sort_by == SortBy.EU_SALES:
            games.sort(key=lambda x: x.eu_sales or 0, reverse=reverse)
        elif sort_by == SortBy.JP_SALES:
            games.sort(key=lambda x: x.jp_sales or 0, reverse=reverse)
        elif sort_by == SortBy.CRITIC_SCORE:
            games.sort(key=lambda x: x.critic_score or 0, reverse=reverse)
        elif sort_by == SortBy.USER_SCORE:
            games.sort(key=lambda x: x.user_score or 0, reverse=reverse)
        elif sort_by == SortBy.YEAR:
            games.sort(key=lambda x: x.year_of_release or 0, reverse=reverse)
        elif sort_by == SortBy.NAME:
            games.sort(key=lambda x: x.name or "", reverse=reverse)
        
        rankings = []
        for i, game in enumerate(games[:limit], 1):
            ranking = GameRanking(rank=i, game=game)
            rankings.append(ranking)
        
        return rankings
    
    def get_games_by_year(self, year: int, limit: int = 10) -> List[GameRanking]:
        """
        Return top games from a specific year.
        
        Args:
            year: Year to filter by
            limit: Number of games to return
            
        Returns:
            List of GameRanking objects
        """
        year_filter = GameFilter(year_from=year, year_to=year)
        return self.get_top_games(
            limit=limit,
            sort_by=SortBy.GLOBAL_SALES,
            descending=True,
            game_filter=year_filter
        )
    
    def get_franchise_stats(self, franchise_name: str) -> dict:
        """
        Return statistics for a specific franchise.
        
        Args:
            franchise_name: Name of the franchise
            
        Returns:
            Dictionary with franchise statistics
        """
        all_games = self.repository.get_all_games()
        
        franchise_games = [
            game for game in all_games
            if franchise_name.lower() in game.name.lower()
        ]
        
        if not franchise_games:
            return {
                "franchise_name": franchise_name,
                "total_games": 0,
                "total_sales": 0.0,
                "average_critic_score": None,
                "average_user_score": None,
                "games": []
            }
        
        total_games = len(franchise_games)
        total_sales = sum(game.global_sales for game in franchise_games)
        
        critic_scores = [game.critic_score for game in franchise_games if game.critic_score is not None]
        user_scores = [game.user_score for game in franchise_games if game.user_score is not None]
        
        avg_critic_score = sum(critic_scores) / len(critic_scores) if critic_scores else None
        avg_user_score = sum(user_scores) / len(user_scores) if user_scores else None
        
        return {
            "franchise_name": franchise_name,
            "total_games": total_games,
            "total_sales": total_sales,
            "average_critic_score": avg_critic_score,
            "average_user_score": avg_user_score,
            "games": [
                {
                    "name": game.name,
                    "platform": game.platform,
                    "year": game.year_of_release,
                    "global_sales": game.global_sales,
                    "critic_score": game.critic_score,
                    "user_score": game.user_score
                }
                for game in franchise_games
            ]
        }
    
    def get_platform_stats(self, platform: str) -> dict:
        """
        Return statistics for a specific platform.
        
        Args:
            platform: Platform name
            
        Returns:
            Dictionary with platform statistics
        """
        platform_filter = GameFilter(platform=platform)
        platform_games = self.repository.get_games_by_filter(platform_filter)
        
        if not platform_games:
            return {
                "platform": platform,
                "total_games": 0,
                "total_sales": 0.0,
                "average_critic_score": None,
                "average_user_score": None,
                "top_games": []
            }
        
        total_games = len(platform_games)
        total_sales = sum(game.global_sales for game in platform_games)
        
        critic_scores = [game.critic_score for game in platform_games if game.critic_score is not None]
        user_scores = [game.user_score for game in platform_games if game.user_score is not None]
        
        avg_critic_score = sum(critic_scores) / len(critic_scores) if critic_scores else None
        avg_user_score = sum(user_scores) / len(user_scores) if user_scores else None
        
        top_games = sorted(platform_games, key=lambda x: x.global_sales or 0, reverse=True)[:10]
        
        return {
            "platform": platform,
            "total_games": total_games,
            "total_sales": total_sales,
            "average_critic_score": avg_critic_score,
            "average_user_score": avg_user_score,
            "top_games": [
                {
                    "name": game.name,
                    "year": game.year_of_release,
                    "global_sales": game.global_sales,
                    "critic_score": game.critic_score,
                    "user_score": game.user_score
                }
                for game in top_games
            ]
        }
    
    def get_genre_stats(self, genre: str) -> dict:
        """
        Return statistics for a specific genre.
        
        Args:
            genre: Genre name
            
        Returns:
            Dictionary with genre statistics
        """
        genre_filter = GameFilter(genre=genre)
        genre_games = self.repository.get_games_by_filter(genre_filter)
        
        if not genre_games:
            return {
                "genre": genre,
                "total_games": 0,
                "total_sales": 0.0,
                "average_critic_score": None,
                "average_user_score": None,
                "top_games": []
            }
        
        total_games = len(genre_games)
        total_sales = sum(game.global_sales for game in genre_games)
        
        critic_scores = [game.critic_score for game in genre_games if game.critic_score is not None]
        user_scores = [game.user_score for game in genre_games if game.user_score is not None]
        
        avg_critic_score = sum(critic_scores) / len(critic_scores) if critic_scores else None
        avg_user_score = sum(user_scores) / len(user_scores) if user_scores else None
        
        top_games = sorted(genre_games, key=lambda x: x.global_sales or 0, reverse=True)[:10]
        
        return {
            "genre": genre,
            "total_games": total_games,
            "total_sales": total_sales,
            "average_critic_score": avg_critic_score,
            "average_user_score": avg_user_score,
            "top_games": [
                {
                    "name": game.name,
                    "platform": game.platform,
                    "year": game.year_of_release,
                    "global_sales": game.global_sales,
                    "critic_score": game.critic_score,
                    "user_score": game.user_score
                }
                for game in top_games
            ]
        }
    
    def search_games(self, query: str, limit: int = 20) -> List[Game]:
        """
        Search games by name.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching games
        """
        all_games = self.repository.get_all_games()
        
        matching_games = [
            game for game in all_games
            if query.lower() in game.name.lower()
        ]
        
        matching_games.sort(key=lambda x: x.global_sales or 0, reverse=True)
        
        return matching_games[:limit]
    
    def get_game_details(self, name: str) -> Optional[Game]:
        """
        Get details of a specific game.
        
        Args:
            name: Game name
            
        Returns:
            Game object or None if not found
        """
        return self.repository.get_game_by_name(name)
    
    def get_available_filters(self) -> dict:
        """
        Return available filter values.
        
        Returns:
            Dictionary with available filter options
        """
        return {
            "platforms": self.repository.get_unique_values("platform"),
            "genres": self.repository.get_unique_values("genre"),
            "publishers": self.repository.get_unique_values("publisher"),
            "developers": self.repository.get_unique_values("developer"),
            "ratings": self.repository.get_unique_values("rating")
        }
