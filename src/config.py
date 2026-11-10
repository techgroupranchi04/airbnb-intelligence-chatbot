"""Application configuration management using Pydantic Settings."""

import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Environment & Server
    APP_ENV: str = Field(default="development", description="Runtime environment")
    API_HOST: str = Field(default="0.0.0.0", description="API host binding")
    API_PORT: int = Field(default=8000, description="API port binding")
    DEBUG: bool = Field(default=False, description="Debug mode")

    # Data & Persistence Paths
    DATA_RAW_DIR: str = Field(default="./data/raw", description="Path to raw JSON datasets")
    CHROMA_PERSIST_DIRECTORY: str = Field(default="./data/chroma_db", description="ChromaDB storage directory")
    EMBEDDING_MODEL_NAME: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="HuggingFace embedding model"
    )

    # LLM Inference Configuration (Ollama / DGX Spark / vLLM)
    LLM_PROVIDER: str = Field(default="ollama", description="LLM provider: ollama, dgx_spark, vllm, or mock")
    OLLAMA_BASE_URL: str = Field(default="http://ollama.aikyamarea51.in", description="Ollama server URL")
    OLLAMA_MODEL: str = Field(default="qwen3-coder:30b", description="Ollama model name")
    LLM_API_BASE: str = Field(default="http://ollama.aikyamarea51.in/v1", description="OpenAI-compatible base URL")
    LLM_API_KEY: str = Field(default="not-needed-for-local", description="API Key for inference endpoint")
    LLM_MODEL_NAME: str = Field(default="qwen3-coder:30b", description="Model name for chat completions")
    LLM_TEMPERATURE: float = Field(default=0.1, description="Sampling temperature")
    LLM_MAX_TOKENS: int = Field(default=512, description="Max response tokens")
    LLM_TIMEOUT_SECONDS: float = Field(default=30.0, description="Timeout for inference requests in seconds")

    # Security & Administration
    ADMIN_API_KEY: str = Field(default="beck-admin-secret-2026", description="API key for /admin endpoints")

    # Observability
    LOG_LEVEL: str = Field(default="INFO", description="Logging verbosity level")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()

