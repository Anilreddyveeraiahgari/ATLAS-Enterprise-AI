"""Centralized environment configuration for AXIOM AI."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_env: str = "development"

    # PostgreSQL
    database_url: str = ""

    # JWT authentication
    jwt_secret: str = ""
    jwt_issuer: str = "atlas-local"
    jwt_audience: str = "atlas-api"
    jwt_expire_minutes: int = 30

    # Local language model
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_chat_model: str = "qwen3:4b"

    # Vector database
    vector_provider: str = "chroma"
    embed_dim: int = 1024
    min_relevance: float = 0.25

    # Local storage
    axiom_data_dir: str = "./data"
    hf_home: str = "./data/huggingface"
    max_upload_bytes: int = 10 * 1024 * 1024

    # Conversation memory
    memory_turns: int = 6

    # Human-in-the-loop approvals
    hitl_enabled: bool = True

    # Observability
    rius_disabled: bool = True
    rius_capture_content: bool = False


@lru_cache
def settings() -> Settings:
    """Return a cached application settings instance."""
    return Settings()