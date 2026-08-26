# src/config.py
from functools import lru_cache
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Directories
    DATA_DIR: str = "./data"
    VECTOR_DIR: str = "./data/vector"
    REPOS_DIR: str = "./data/repos"

    # Datastores
    QDRANT_URL: str | None = None
    QDRANT_API_KEY: str | None = None
    DATABASE_URL: str = "sqlite:///./aca.db"  # sensible default for local dev

    # Model choice (small & CPU-friendly)
    LOCAL_LLM_ID: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    # Or: "Qwen/Qwen2.5-0.5B-Instruct"

    # Pydantic v2 settings config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unexpected env vars
    )

@lru_cache
def get_settings() -> Settings:
    s = Settings()
    os.makedirs(s.DATA_DIR, exist_ok=True)
    os.makedirs(s.VECTOR_DIR, exist_ok=True)
    os.makedirs(s.REPOS_DIR, exist_ok=True)
    return s
