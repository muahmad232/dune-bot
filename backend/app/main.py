"""
Dune Chatbot — FastAPI Application Entry Point

Startup order:
  1. Load settings (validated at import time)
  2. Initialize embedding model (ONNX, loaded once, cached in lifespan)
  3. Initialize reranker (cross-encoder, loaded once)
  4. Mount routes
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.router import chat as chat_router

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# App State: models loaded once at startup
# ──────────────────────────────────────────────

class AppState:
    embedder = None
    reranker = None
    supabase_client = None


app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Load heavy models once at startup; release on shutdown.
    We store them on `app_state` (a simple namespace) so services can import
    them without circular dependency issues.
    """
    logger.info("🚀 Starting Dune Chatbot API...")

    # Load embedding model (ONNX for CPU speed)
    logger.info(f"Loading embedding model: {settings.embed_model}")
    from sentence_transformers import SentenceTransformer
    app_state.embedder = SentenceTransformer(settings.embed_model, backend="onnx")
    logger.info("✅ Embedding model ready")

    # Load cross-encoder reranker
    logger.info(f"Loading reranker: {settings.reranker_model}")
    from sentence_transformers import CrossEncoder
    app_state.reranker = CrossEncoder(settings.reranker_model)
    logger.info("✅ Reranker ready")

    # Initialize Supabase client
    logger.info("Connecting to Supabase...")
    from supabase import create_client, ClientOptions
    app_state.supabase_client = create_client(
        settings.supabase_url, 
        settings.supabase_service_key,
        options=ClientOptions(schema="dune_rag")
    )
    logger.info("✅ Supabase connected")

    logger.info("🏜️  Dune Oracle is ready. The spice must flow.")
    yield

    # Cleanup (FastAPI handles this on shutdown signal)
    logger.info("Shutting down...")
    app_state.embedder = None
    app_state.reranker = None
    app_state.supabase_client = None


# ──────────────────────────────────────────────
# FastAPI App
# ──────────────────────────────────────────────

app = FastAPI(
    title="Dune Oracle API",
    description=(
        "A RAG-powered chatbot for the Dune universe. "
        "Grounded in the 6 Frank Herbert novels and the Dune Fandom Wiki."
    ),
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.app_env == "development" else None,
    redoc_url="/redoc" if settings.app_env == "development" else None,
)

# CORS — allow frontend origins defined in settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# Routes
# ──────────────────────────────────────────────

app.include_router(chat_router.router, prefix="/chat", tags=["Chat"])


@app.get("/health", tags=["Health"])
async def health_check():
    """Quick health check — verifies all services are up."""
    from app.models.schemas import HealthResponse
    return HealthResponse(
        status="ok" if all([
            app_state.embedder,
            app_state.reranker,
            app_state.supabase_client,
        ]) else "degraded",
        embed_model=settings.embed_model,
        reranker_model=settings.reranker_model,
        supabase_connected=app_state.supabase_client is not None,
        groq_connected=bool(settings.groq_api_key),
    )


@app.get("/", tags=["Root"])
async def root():
    return {"message": "The spice must flow. Use /docs to explore the API."}
