"""
Endpoints for AI integration and RAG.
Demonstrates knowledge in LLM middlewares.
"""
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.services.game_service import GameService
from app.services.embedding_service import EmbeddingService
from app.repositories.game_repository import GameRepository


router = APIRouter(prefix="/ai", tags=["AI Integration"])


class SemanticSearchRequest(BaseModel):
    """Model for semantic search requests."""
    query: str
    limit: int = 10
    min_similarity: float = 0.1


class GameRecommendationRequest(BaseModel):
    """Model for recommendation requests."""
    game_name: str
    limit: int = 5
    include_similarity_scores: bool = True


class RAGContextRequest(BaseModel):
    """Model for RAG context requests."""
    question: str
    context_type: str = "games"
    limit: int = 5


def get_ai_services() -> tuple[GameService, EmbeddingService]:
    """Return services needed for AI integration."""
    repository = GameRepository()
    game_service = GameService(repository)
    embedding_service = EmbeddingService(repository)
    return game_service, embedding_service


@router.post("/semantic-search")
async def semantic_search(
    request: SemanticSearchRequest,
    services: tuple[GameService, EmbeddingService] = Depends(get_ai_services)
) -> Dict[str, Any]:
    """
    Perform semantic search on games using embeddings.
    
    Demonstrates:
    - Local embedding system (TF-IDF)
    - Semantic similarity search
    - Context preparation for LLMs
    """
    game_service, embedding_service = services
    
    results = embedding_service.semantic_search(
        query=request.query,
        limit=request.limit
    )
    
    filtered_results = [
        result for result in results
        if result["similarity_score"] >= request.min_similarity
    ]
    
    return {
        "query": request.query,
        "results": filtered_results,
        "total_found": len(filtered_results),
        "embedding_stats": embedding_service.get_embedding_stats()
    }


@router.post("/recommendations")
async def get_game_recommendations(
    request: GameRecommendationRequest,
    services: tuple[GameService, EmbeddingService] = Depends(get_ai_services)
) -> Dict[str, Any]:
    """
    Get game recommendations based on a reference game.
    
    Demonstrates:
    - Similarity-based recommendations
    - Fallback to semantic search
    - Context for recommendation systems
    """
    game_service, embedding_service = services
    
    reference_game = game_service.get_game_details(request.game_name)
    
    if not reference_game:
        search_results = embedding_service.semantic_search(
            query=request.game_name,
            limit=request.limit
        )
        
        if not search_results:
            raise HTTPException(
                status_code=404,
                detail=f"No games found for '{request.game_name}'. Try using a specific game name or use the /semantic-search endpoint for questions."
            )
        
        return {
            "query": request.game_name,
            "search_type": "semantic_search_fallback",
            "recommendations": search_results,
            "total_recommendations": len(search_results),
            "algorithm": "semantic_search_fallback",
            "note": "Specific game not found. Returning games related to the query."
        }
    
    similar_games = embedding_service.find_similar_games(
        game=reference_game,
        limit=request.limit
    )
    
    return {
        "reference_game": reference_game,
        "search_type": "exact_match",
        "recommendations": similar_games,
        "total_recommendations": len(similar_games),
        "algorithm": "cosine_similarity_embeddings"
    }


@router.post("/rag-context")
async def get_rag_context(
    request: RAGContextRequest,
    services: tuple[GameService, EmbeddingService] = Depends(get_ai_services)
) -> Dict[str, Any]:
    """
    Generate context for RAG (Retrieval-Augmented Generation).
    
    Demonstrates:
    - Context preparation for LLMs
    - Structured data formatting
    - RAG pipeline integration
    """
    game_service, embedding_service = services
    
    search_results = embedding_service.semantic_search(
        query=request.question,
        limit=request.limit
    )
    
    if not search_results:
        return {
            "question": request.question,
            "context_type": request.context_type,
            "context_games": [],
            "context_text": "No relevant games found for the question.",
            "total_context_items": 0,
            "ready_for_llm": False
        }
    
    context_games = []
    for result in search_results:
        game = result["game"]
        context_games.append({
            "name": game.name,
            "platform": game.platform,
            "year": game.year_of_release,
            "genre": game.genre,
            "publisher": game.publisher,
            "global_sales": game.global_sales,
            "critic_score": game.critic_score,
            "user_score": game.user_score,
            "relevance_score": result["similarity_score"]
        })
    
    context_text = "Context of games relevant to the question:\n"
    context_text += f"Question: {request.question}\n\n"
    context_text += "Games found:\n"
    
    for i, game in enumerate(context_games, 1):
        context_text += f"{i}. {game['name']} ({game['platform']}, {game['year']}) - "
        context_text += f"Genre: {game['genre']}, Publisher: {game['publisher']}, "
        context_text += f"Sales: {game['global_sales']:.2f}M, "
        context_text += f"Critic Score: {game['critic_score']}, "
        context_text += f"User Score: {game['user_score']}, "
        context_text += f"Relevance: {game['relevance_score']:.3f}\n"
    
    return {
        "question": request.question,
        "context_type": request.context_type,
        "context_games": context_games,
        "context_text": context_text,
        "total_context_items": len(context_games),
        "ready_for_llm": True
    }


@router.get("/embedding-stats")
async def get_embedding_stats(
    services: tuple[GameService, EmbeddingService] = Depends(get_ai_services)
) -> Dict[str, Any]:
    """
    Return embedding system statistics.
    
    Demonstrates:
    - System monitoring capabilities
    - Embedding system health
    - Performance metrics
    """
    _, embedding_service = services
    
    stats = embedding_service.get_embedding_stats()
    
    return {
        "embedding_system": "TF-IDF Vectorizer",
        "status": "operational",
        "stats": stats,
        "llm_integration_ready": True,
        "rag_capable": True
    }


@router.get("/llm-prompt-examples")
async def get_llm_prompt_examples() -> Dict[str, Any]:
    """
    Return examples of optimized prompts for LLMs.
    
    Demonstrates:
    - Prompt engineering knowledge
    - LLM integration patterns
    - Context optimization
    """
    return {
        "prompt_examples": {
            "game_recommendation": {
                "system_prompt": "You are a video game expert assistant. Use the provided game data to answer questions about games, provide recommendations, and analyze gaming trends.",
                "user_prompt_template": "Based on the following game data: {context}\n\nQuestion: {question}\n\nProvide a detailed answer using the game information provided."
            },
            "game_analysis": {
                "system_prompt": "You are a data analyst specializing in video game market research. Analyze the provided game data and provide insights.",
                "user_prompt_template": "Analyze these games: {context}\n\nFocus on: {analysis_type}\n\nProvide insights and trends."
            },
            "franchise_comparison": {
                "system_prompt": "You are a gaming industry expert. Compare and analyze video game franchises based on the provided data.",
                "user_prompt_template": "Compare these game franchises: {context}\n\nAnalyze their performance, trends, and market position."
            }
        },
        "integration_notes": {
            "openai_compatible": True,
            "anthropic_compatible": True,
            "huggingface_compatible": True,
            "context_window_optimized": True
        }
    }



