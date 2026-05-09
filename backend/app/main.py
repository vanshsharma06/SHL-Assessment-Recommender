"""
Main FastAPI application for the SHL Assessment Recommender.
"""
import os
import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import sys

from app.config import settings
from app.models.schemas import HealthResponse
from app.routes.chat import router as chat_router, initialize_services
from app.services.llm_service import LLMService
from app.rag.vector_store import VectorStore, RAGRetriever


# Create logs directory
Path("logs").mkdir(exist_ok=True)

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log_level
)
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    level=settings.log_level
)


# Global services
_llm_service: LLMService = None
_rag_retriever: RAGRetriever = None


def load_catalog() -> list:
    """Load the SHL catalog from JSON file."""
    catalog_path = settings.catalog_path

    if not os.path.exists(catalog_path):
        logger.warning(f"Catalog not found at {catalog_path}")
        return []

    with open(catalog_path, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    logger.info(f"Loaded {len(catalog)} assessments from catalog")
    return catalog


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting SHL Assessment Recommender API")

    global _llm_service, _rag_retriever

    try:
        # Initialize LLM service
        logger.info("Initializing LLM service...")
        _llm_service = LLMService()

        # Initialize vector store
        logger.info("Initializing vector store...")
        vector_store = VectorStore()

        # Try to load existing index, or build from catalog
        try:
            vector_store.load()
            logger.info("Loaded existing vector index")
        except FileNotFoundError:
            logger.info("Building new vector index from catalog...")
            catalog = load_catalog()

            if not catalog:
                logger.warning("No catalog data available. Please run the scraper first.")
            else:
                vector_store.build_index(catalog)

        # Initialize RAG retriever
        _rag_retriever = RAGRetriever(vector_store)

        # Initialize router services
        initialize_services(_llm_service, _rag_retriever)

        logger.info("All services initialized successfully")

    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down SHL Assessment Recommender API")


# Create FastAPI app
app = FastAPI(
    title="SHL Assessment Recommender API",
    description="AI-powered conversational agent for discovering SHL assessments",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal error occurred"}
    )


# Include routers
app.include_router(chat_router, prefix="/api")


# Root endpoint
@app.get("/", response_model=dict)
async def root():
    """Root endpoint."""
    return {
        "message": "SHL Assessment Recommender API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "chat": "/api/chat"
        }
    }


# Health endpoint (also at root level for convenience)
@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(status="ok")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
