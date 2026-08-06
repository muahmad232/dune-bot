"""
Dune Chatbot — Application Configuration
Loaded from environment variables via pydantic-settings.
All settings are validated at startup; missing required values raise a clear error.
"""

from functools import lru_cache
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


from pathlib import Path

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Supabase ──────────────────────────────────────────────
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_service_key: str = Field(..., description="Supabase service_role key")

    # ── Hugging Face ──────────────────────────────────────────
    hf_api_key: str = Field(default="", description="Hugging Face API key for Inference API")

    # ── Groq LLM ─────────────────────────────────────────────
    groq_api_key: str = Field(..., description="Groq Cloud API key")
    groq_model_primary: str = Field(default="llama-3.3-70b-versatile")
    groq_model_fallback: str = Field(default="llama-3.1-8b-instant")
    groq_max_tokens: int = Field(default=1024)
    groq_temperature: float = Field(default=0.2)
    # Dedicated model for voice pipeline (smaller = lower latency + higher TPM)
    voice_llm_model: str = Field(default="llama-3.1-8b-instant")

    # ── LiveKit ───────────────────────────────────────────────
    livekit_url: str = Field(default="", description="LiveKit Cloud WSS URL")
    livekit_api_key: str = Field(default="", description="LiveKit API key")
    livekit_api_secret: str = Field(default="", description="LiveKit API secret")

    # ── Embedding model ───────────────────────────────────────
    embed_model: str = Field(default="BAAI/bge-small-en-v1.5")
    embed_batch_size: int = Field(default=64)

    # ── Reranker ─────────────────────────────────────────────
    reranker_model: str = Field(default="cross-encoder/ms-marco-MiniLM-L-6-v2")

    # ── Retrieval parameters ──────────────────────────────────
    retrieval_candidate_count: int = Field(
        default=20,
        description="Number of candidates fetched from Supabase before reranking",
    )
    retrieval_final_count: int = Field(
        default=8,
        description="Final top-k chunks sent to the LLM as context",
    )

    # ── Conversation memory ───────────────────────────────────
    memory_max_messages: int = Field(
        default=5,
        description="Sliding window: number of past user+assistant message pairs kept",
    )

    # ── App ───────────────────────────────────────────────────
    log_level: str = Field(default="INFO")
    app_env: str = Field(default="development")
    cors_origins: str = Field(default="http://localhost:3000")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @field_validator("groq_temperature")
    @classmethod
    def validate_temperature(cls, v: float) -> float:
        if not 0.0 <= v <= 2.0:
            raise ValueError("groq_temperature must be between 0.0 and 2.0")
        return v


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    Use this everywhere instead of instantiating Settings() directly.

    Example:
        from app.config import get_settings
        settings = get_settings()
    """
    return Settings()
