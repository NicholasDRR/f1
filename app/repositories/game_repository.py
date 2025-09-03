"""
Repository for game data access.
"""
import math
import pandas as pd
from typing import List, Optional
from pathlib import Path

from app.models.game import Game, GameFilter, GameSummary
from app.config import settings


class GameRepository:
    """Repository for game data operations."""
    
    def __init__(self):
        """Initialize the repository by loading the dataset."""
        self._data: Optional[pd.DataFrame] = None
        self._load_data()
    
    def _load_data(self) -> None:
        """Load the dataset from CSV file."""
        try:
            dataset_path = Path(settings.dataset_path)
            if not dataset_path.exists():
                raise FileNotFoundError(f"Dataset not found: {dataset_path}")
            
            self._data = pd.read_csv(dataset_path)
            self._prepare_data()
            
        except Exception as e:
            raise RuntimeError(f"Error loading dataset: {str(e)}")
    
    def _prepare_data(self) -> None:
        """Prepare and clean the dataset data."""
        if self._data is None:
            return
        
        self._data.columns = [
            'name', 'platform', 'year_of_release', 'genre', 'publisher',
            'na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales',
            'critic_score', 'critic_count', 'user_score', 'user_count',
            'developer', 'rating'
        ]
        
        self._data['year_of_release'] = pd.to_numeric(
            self._data['year_of_release'], errors='coerce'
        )
        
        sales_columns = ['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales']
        for col in sales_columns:
            self._data[col] = pd.to_numeric(self._data[col], errors='coerce').fillna(0.0)
            self._data[col] = self._data[col].replace([float('inf'), float('-inf')], 0.0)
        
        score_columns = ['critic_score', 'user_score']
        for col in score_columns:
            self._data[col] = pd.to_numeric(self._data[col], errors='coerce')
            self._data[col] = self._data[col].replace([float('inf'), float('-inf')], None)
        
        count_columns = ['critic_count', 'user_count']
        for col in count_columns:
            self._data[col] = pd.to_numeric(self._data[col], errors='coerce').astype('Int64')
        
        self._data = self._data.dropna(subset=['name'])
        
        text_columns = ['platform', 'genre', 'publisher', 'developer', 'rating']
        for col in text_columns:
            self._data[col] = self._data[col].fillna('')
    
    def get_all_games(self) -> List[Game]:
        """Return all games from the dataset."""
        if self._data is None:
            return []
        
        games = []
        for _, row in self._data.iterrows():
            try:
                game = Game(**row.to_dict())
                games.append(game)
            except Exception:
                continue
        
        return games
    
    def get_games_by_filter(self, game_filter: GameFilter) -> List[Game]:
        """Return games filtered by specified criteria."""
        if self._data is None:
            return []
        
        filtered_data = self._data.copy()
        
        if game_filter.platform:
            filtered_data = filtered_data[
                filtered_data['platform'].str.contains(game_filter.platform, case=False, na=False)
            ]
        
        if game_filter.genre:
            filtered_data = filtered_data[
                filtered_data['genre'].str.contains(game_filter.genre, case=False, na=False)
            ]
        
        if game_filter.publisher:
            filtered_data = filtered_data[
                filtered_data['publisher'].str.contains(game_filter.publisher, case=False, na=False)
            ]
        
        if game_filter.year_from:
            filtered_data = filtered_data[
                filtered_data['year_of_release'] >= game_filter.year_from
            ]
        
        if game_filter.year_to:
            filtered_data = filtered_data[
                filtered_data['year_of_release'] <= game_filter.year_to
            ]
        
        if game_filter.min_sales:
            filtered_data = filtered_data[
                filtered_data['global_sales'] >= game_filter.min_sales
            ]
        
        if game_filter.min_critic_score:
            filtered_data = filtered_data[
                filtered_data['critic_score'] >= game_filter.min_critic_score
            ]
        
        if game_filter.min_user_score:
            filtered_data = filtered_data[
                filtered_data['user_score'] >= game_filter.min_user_score
            ]
        
        games = []
        for _, row in filtered_data.iterrows():
            try:
                game = Game(**row.to_dict())
                games.append(game)
            except Exception:
                continue
        
        return games
    
    def get_game_by_name(self, name: str) -> Optional[Game]:
        """Return a specific game by name."""
        if self._data is None:
            return None
        
        exact_match = self._data[
            self._data['name'].str.lower() == name.lower()
        ]
        
        if not exact_match.empty:
            try:
                return Game(**exact_match.iloc[0].to_dict())
            except Exception:
                pass
        
        partial_match = self._data[
            self._data['name'].str.contains(name, case=False, na=False)
        ]
        
        if not partial_match.empty:
            try:
                return Game(**partial_match.iloc[0].to_dict())
            except Exception:
                pass
        
        return None
    
    def get_dataset_summary(self) -> GameSummary:
        """Return dataset summary statistics."""
        if self._data is None:
            return GameSummary(
                total_games=0,
                year_range=(0, 0),
                total_global_sales=0.0,
                average_critic_score=None,
                average_user_score=None,
                platforms_count=0,
                genres_count=0,
                publishers_count=0
            )
        
        total_games = len(self._data)
        total_global_sales = self._data['global_sales'].sum()
        
        valid_years = self._data['year_of_release'].dropna()
        year_range = (int(valid_years.min()), int(valid_years.max())) if not valid_years.empty else (0, 0)
        
        avg_critic_score = self._data['critic_score'].mean() if not self._data['critic_score'].isna().all() else None
        avg_user_score = self._data['user_score'].mean() if not self._data['user_score'].isna().all() else None
        
        if avg_critic_score is not None and (math.isnan(avg_critic_score) or math.isinf(avg_critic_score)):
            avg_critic_score = None
        if avg_user_score is not None and (math.isnan(avg_user_score) or math.isinf(avg_user_score)):
            avg_user_score = None
        
        platforms_count = self._data['platform'].nunique()
        genres_count = self._data['genre'].nunique()
        publishers_count = self._data['publisher'].nunique()
        
        return GameSummary(
            total_games=total_games,
            year_range=year_range,
            total_global_sales=total_global_sales,
            average_critic_score=avg_critic_score,
            average_user_score=avg_user_score,
            platforms_count=platforms_count,
            genres_count=genres_count,
            publishers_count=publishers_count
        )
    
    def get_unique_values(self, column: str) -> List[str]:
        """Return unique values for a specific column."""
        if self._data is None or column not in self._data.columns:
            return []
        
        unique_values = self._data[column].dropna().unique().tolist()
        return [str(value) for value in unique_values if value != '']
    

