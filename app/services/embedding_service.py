"""
Embedding service for semantic game search.
Prepares the project for RAG and LLM integration.
"""
from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.game import Game
from app.repositories.game_repository import GameRepository


class EmbeddingService:
    """
    Service for embedding generation and semantic search.
    
    Demonstrates knowledge in:
    - Data vectorization
    - Embeddings for RAG
    - Semantic search
    - LLM integration preparation
    """
    
    def __init__(self, repository: GameRepository):
        """Initialize the embedding service."""
        self.repository = repository
        self.vectorizer = None
        self.game_embeddings = None
        self.games_list = []
        self._build_embeddings()
    
    def _build_embeddings(self) -> None:
        """
        Build embeddings for all games.
        
        Creates vector representations of games based on:
        - Game name
        - Genre
        - Platform
        - Publisher
        - Combined textual description
        """
        games = self.repository.get_all_games()
        self.games_list = games
        
        game_descriptions = []
        for game in games:
            description = self._create_game_description(game)
            game_descriptions.append(description)
        
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2
        )
        
        self.game_embeddings = self.vectorizer.fit_transform(game_descriptions)
    
    def _create_game_description(self, game: Game) -> str:
        """
        Create a textual description of a game for embedding.
        
        Args:
            game: Game object
            
        Returns:
            Textual description string
        """
        description_parts = [
            game.name or "",
            game.genre or "",
            game.genre or "",
            game.genre or "",
            game.platform or "",
            game.publisher or "",
            str(game.year_of_release) if game.year_of_release else "",
            game.developer or "",
            game.rating or ""
        ]
        
        description = " ".join([part for part in description_parts if part])
        
        return description
    
    def _enhance_query_for_genre_search(self, query: str) -> str:
        """
        Enhance query with genre-specific terms for better search.
        
        Args:
            query: Original query
            
        Returns:
            Enhanced query with genre terms
        """
        genre_mappings = {
            'rpg': 'genre role-playing type role-playing category role-playing',
            'action': 'genre action type action category action',
            'adventure': 'genre adventure type adventure category adventure',
            'sports': 'genre sports type sports category sports',
            'racing': 'genre racing type racing category racing',
            'fighting': 'genre fighting type fighting category fighting',
            'shooter': 'genre shooter type shooter category shooter',
            'platform': 'genre platform type platform category platform',
            'puzzle': 'genre puzzle type puzzle category puzzle',
            'simulation': 'genre simulation type simulation category simulation',
            'strategy': 'genre strategy type strategy category strategy',
            'misc': 'genre misc type misc category misc'
        }
        
        query_lower = query.lower()
        enhanced_query = query
        
        for genre_key, genre_terms in genre_mappings.items():
            if genre_key in query_lower:
                enhanced_query += f" {genre_terms}"
                break
        
        return enhanced_query
    
    def _is_relevant_to_query(self, game: Game, query: str) -> bool:
        """
        Check if a game is relevant to the query based on genre matching.
        
        Args:
            game: Game object
            query: Search query
            
        Returns:
            True if game is relevant to query
        """
        query_lower = query.lower()
        
        genre_mappings = {
            'rpg': ['role-playing', 'role playing'],
            'action': ['action'],
            'adventure': ['adventure'],
            'sports': ['sports'],
            'racing': ['racing'],
            'fighting': ['fighting'],
            'shooter': ['shooter'],
            'platform': ['platform'],
            'puzzle': ['puzzle'],
            'simulation': ['simulation'],
            'strategy': ['strategy'],
            'misc': ['misc']
        }
        
        mentioned_genres = []
        for genre_key, genre_terms in genre_mappings.items():
            if genre_key in query_lower:
                mentioned_genres.extend(genre_terms)
        
        if not mentioned_genres:
            return True
        
        if game.genre:
            game_genre_lower = game.genre.lower()
            for mentioned_genre in mentioned_genres:
                if mentioned_genre.lower() in game_genre_lower:
                    return True
        
        return False
    
    def semantic_search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Perform semantic search on games.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of games with similarity scores
        """
        if not self.vectorizer or self.game_embeddings is None:
            return []
        
        enhanced_query = self._enhance_query_for_genre_search(query)
        
        query_vector = self.vectorizer.transform([enhanced_query])
        
        similarities = cosine_similarity(query_vector, self.game_embeddings).flatten()
        
        top_indices = np.argsort(similarities)[::-1][:limit * 2]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:
                game = self.games_list[idx]
                
                if self._is_relevant_to_query(game, query):
                    result = {
                        "game": game,
                        "similarity_score": float(similarities[idx]),
                        "description": self._create_game_description(game)
                    }
                    results.append(result)
                    
                    if len(results) >= limit:
                        break
        
        return results
    
    def find_similar_games(self, game: Game, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Find games similar to a given game.
        
        Args:
            game: Reference game
            limit: Maximum number of similar games
            
        Returns:
            List of similar games with similarity scores
        """
        if not self.vectorizer or self.game_embeddings is None:
            return []
        
        game_embedding = self.get_game_embedding(game)
        if game_embedding is None:
            return []
        
        similarities = cosine_similarity([game_embedding], self.game_embeddings).flatten()
        
        top_indices = np.argsort(similarities)[::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0 and self.games_list[idx].name != game.name:
                similar_game = self.games_list[idx]
                result = {
                    "game": similar_game,
                    "similarity_score": float(similarities[idx]),
                    "description": self._create_game_description(similar_game)
                }
                results.append(result)
                
                if len(results) >= limit:
                    break
        
        return results
    
    def get_game_embedding(self, game: Game) -> Optional[np.ndarray]:
        """
        Return the embedding of a specific game.
        
        Args:
            game: Game object
            
        Returns:
            A numpy array representing the game embedding, or None if vectorizer is not ready
        """
        if self.vectorizer and self.game_embeddings is not None:
            description = self._create_game_description(game)
            return self.vectorizer.transform([description]).toarray()[0]
        return None
    
    def get_embedding_stats(self) -> Dict[str, Any]:
        """
        Return statistics about the embedding system.
        
        Returns:
            Dictionary with embedding statistics
        """
        if not self.vectorizer or self.game_embeddings is None:
            return {
                "status": "not_initialized",
                "total_games": 0,
                "vocabulary_size": 0,
                "embedding_dimensions": 0
            }
        
        return {
            "status": "initialized",
            "total_games": len(self.games_list),
            "vocabulary_size": len(self.vectorizer.vocabulary_),
            "embedding_dimensions": self.game_embeddings.shape[1],
            "vectorizer_type": "TF-IDF",
            "max_features": self.vectorizer.max_features,
            "ngram_range": self.vectorizer.ngram_range,
            "min_df": self.vectorizer.min_df
        }
