"""
API routes for the SHL Assessment Recommender.
"""
import uuid
from typing import List
from fastapi import APIRouter, HTTPException, status
from loguru import logger

from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    Message,
    Recommendation
)
from app.services.llm_service import LLMService, Intent
from app.rag.vector_store import RAGRetriever


router = APIRouter()

# Global services (will be initialized in main.py)
_llm_service: LLMService = None
_rag_retriever: RAGRetriever = None


def initialize_services(llm_service: LLMService, rag_retriever: RAGRetriever):
    """Initialize the services for the router."""
    global _llm_service, _rag_retriever
    _llm_service = llm_service
    _rag_retriever = rag_retriever


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(status="ok")


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Chat endpoint for the SHL Assessment Recommender.

    This endpoint processes user messages and returns:
    - A conversational response
    - Relevant SHL assessment recommendations (when applicable)
    - Conversation ID for tracking
    - Detected intent

    The API is stateless - all conversation context must be included
    in the history array.
    """
    if _llm_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service not initialized"
        )

    try:
        # Generate or use existing conversation ID
        conversation_id = request.conversation_id or str(uuid.uuid4())

        # DEBUG: Log the full history received
        logger.info(f"CHAT DEBUG - Conversation {conversation_id}:")
        logger.info(f"  Current message: '{request.message}'")
        logger.info(f"  History length: {len(request.history)}")
        for i, msg in enumerate(request.history):
            logger.info(f"    History[{i}]: role={msg.role.value}, content='{msg.content[:50]}...'")

        # Build full message history
        messages: List[dict] = []

        # Add history
        for msg in request.history:
            messages.append({
                "role": msg.role.value,
                "content": msg.content
            })

        # Add current message
        messages.append({
            "role": "user",
            "content": request.message
        })

        # Detect intent
        intent = _llm_service.detect_intent(request.message, messages[:-1])

        logger.info(f"CHAT DEBUG - Conversation {conversation_id}: Detected intent={intent.value}")

        # Handle different intents
        if intent == Intent.GREETING:
            response_text = "Hello! I'm your SHL Assessment Consultant. I can help you find the perfect assessments for your hiring needs. Tell me about the role you're hiring for, and I'll recommend relevant SHL assessments."
            recommendations = []

        elif intent == Intent.CLARIFICATION:
            logger.info(f"CHAT DEBUG - Calling ask_clarification for message: '{request.message[:50]}'")
            response_text = _llm_service.ask_clarification(request.message, messages[:-1])
            recommendations = []

        else:
            # For recommendation_request and general, retrieve and generate
            logger.info(f"CHAT DEBUG - Calling generate_response for intent={intent.value}")
            # Build search query
            search_query = " ".join([msg.get("content", "") for msg in messages if msg.get("role") == "user"])

            # Retrieve relevant assessments (handle empty catalog gracefully)
            retrieved_assessments = []
            if _rag_retriever is not None:
                try:
                    retrieved_assessments = _rag_retriever.retrieve(search_query, top_k=10)
                except Exception as e:
                    logger.warning(f"RAG retrieval failed: {e}. Using LLM without context.")

            # Force recommendations if intent is recommendation_request
            force_recommendations = (intent == Intent.RECOMMENDATION_REQUEST)

            # Generate response
            response_text, recs = _llm_service.generate_response(
                request.message,
                messages[:-1],
                retrieved_assessments,
                force_recommendations=force_recommendations
            )

            # Convert to Recommendation models
            recommendations = [
                Recommendation(**rec) for rec in recs
            ]

        logger.info(f"Conversation {conversation_id}: Generated response with {len(recommendations)} recommendations")

        return ChatResponse(
            message=response_text,
            recommendations=recommendations,
            conversation_id=conversation_id,
            intent=intent.value
        )

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your request"
        )
