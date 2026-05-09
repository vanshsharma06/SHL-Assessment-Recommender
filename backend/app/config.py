"""
Configuration module for the SHL Assessment Recommender.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings."""

    # OpenRouter API Configuration
    api_key: str = ""
    model_name: str = "google/gemma-4-26b-a4b-it:free"
    openrouter_base_url: str = "https://openrouter.ai/api/v1/chat/completions"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Logging
    log_level: str = "INFO"

    # Data paths
    catalog_path: str = "data/catalog/shl_catalog.json"
    vector_db_path: str = "data/vector_db"

    # RAG Configuration
    top_k_results: int = 5
    similarity_threshold: float = 0.3
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_device: str = "cpu"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
