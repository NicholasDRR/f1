"""
Data models for games.
"""
import math
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class GameBase(BaseModel):
    """Base model for games."""
    
    name: str = Field(..., description="Game name")
    platform: str = Field(..., description="Game platform")
    year_of_release: Optional[int] = Field(None, description="Release year")
    genre: Optional[str] = Field(None, description="Game genre")
    publisher: Optional[str] = Field(None, description="Game publisher")
    developer: Optional[str] = Field(None, description="Game developer")
    rating: Optional[str] = Field(None, description="Age rating")


class GameSales(BaseModel):
    """Model for sales data."""
    
    na_sales: float = Field(0.0, description="North America sales (millions)")
    eu_sales: float = Field(0.0, description="Europe sales (millions)")
    jp_sales: float = Field(0.0, description="Japan sales (millions)")
    other_sales: float = Field(
        0.0, description="Other regions sales (millions)"
    )
    global_sales: float = Field(0.0, description="Global sales (millions)")
    
    @field_validator('na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales')
    @classmethod
    def validate_sales(cls, v):
        """Validate sales values to ensure JSON compatibility."""
        if math.isnan(v) or math.isinf(v):
            return 0.0
        return v


class GameScores(BaseModel):
    """Model for review data."""
    
    critic_score: Optional[float] = Field(None, description="Critic score (0-100)")
    critic_count: Optional[int] = Field(
        None, description="Number of critic reviews"
    )
    user_score: Optional[float] = Field(None, description="User score (0-10)")
    user_count: Optional[int] = Field(
        None, description="Number of user reviews"
    )
    
    @field_validator('critic_score', 'user_score')
    @classmethod
    def validate_scores(cls, v):
        """Validate score values to ensure JSON compatibility."""
        if v is None:
            return None
        if math.isnan(v) or math.isinf(v):
            return None
        return v


class Game(GameBase, GameSales, GameScores):
    """Complete game model."""
    
    class Config:
        from_attributes = True


class GameSummary(BaseModel):
    """Model for dataset statistics summary."""
    
    total_games: int = Field(..., description="Total games in dataset")
    year_range: tuple[int, int] = Field(
        ..., description="Period covered (start year, end year)"
    )
    total_global_sales: float = Field(
        ..., description="Total global sales (millions)"
    )
    average_critic_score: Optional[float] = Field(
        None, description="Average critic score"
    )
    average_user_score: Optional[float] = Field(
        None, description="Average user score"
    )
    platforms_count: int = Field(..., description="Number of unique platforms")
    genres_count: int = Field(..., description="Number of unique genres")
    publishers_count: int = Field(..., description="Number of unique publishers")
    
    @field_validator('total_global_sales', 'average_critic_score', 'average_user_score')
    @classmethod
    def validate_summary_values(cls, v):
        """Validate summary values to ensure JSON compatibility."""
        if v is None:
            return None
        if math.isnan(v) or math.isinf(v):
            return None
        return v


class GameRanking(BaseModel):
    """Model for game rankings."""
    
    rank: int = Field(..., description="Ranking position")
    game: Game = Field(..., description="Game data")
    
    
class GameFilter(BaseModel):
    """Model for search filters."""
    
    platform: Optional[str] = Field(None, description="Filter by platform")
    genre: Optional[str] = Field(None, description="Filter by genre")
    publisher: Optional[str] = Field(None, description="Filter by publisher")
    year_from: Optional[int] = Field(None, description="Start year")
    year_to: Optional[int] = Field(None, description="End year")
    min_sales: Optional[float] = Field(
        None, description="Minimum sales (millions)"
    )
    min_critic_score: Optional[float] = Field(
        None, description="Minimum critic score"
    )
    min_user_score: Optional[float] = Field(
        None, description="Minimum user score"
    )
