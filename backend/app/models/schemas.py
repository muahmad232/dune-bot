"""Dune Chatbot — Pydantic schemas for API request/response models."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


# ──────────────────────────────────────────────
# Request Models
# ──────────────────────────────────────────────

class ChatRequest(BaseModel):
    """Payload for POST /chat."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The user's message or question.",
        examples=["Who is the Kwisatz Haderach?"],
    )
    session_id: str | None = Field(
        default=None,
        description=(
            "Optional session UUID for conversation continuity. "
            "If omitted, a stateless single-turn response is returned."
        ),
    )
    # Optional hard filters — override intent-based routing if provided
    book_filter: int | None = Field(
        default=None,
        ge=1,
        le=6,
        description="Restrict retrieval to a specific Herbert book (1–6).",
    )
    source_filter: Literal["wiki", "book", "both"] | None = Field(
        default=None,
        description="Force retrieval from a specific source. Defaults to auto-routing.",
    )


# ──────────────────────────────────────────────
# Response Models
# ──────────────────────────────────────────────

class SourceReference(BaseModel):
    """Metadata for a single retrieved chunk used as context."""

    source_type: Literal["wiki", "book"]
    title: str                   # page_title or book_title
    section: str | None = None   # wiki section, e.g. "Early life"
    chapter: str | None = None   # book chapter identifier
    url: str | None = None       # canonical wiki URL (None for books)
    book_number: int | None = None
    is_quote: bool = False


class ChatResponse(BaseModel):
    """Response payload for POST /chat."""

    answer: str
    sources: list[SourceReference] = Field(default_factory=list)
    intent: str = Field(
        description=(
            "Detected intent: QUOTE_REQUEST | FACTUAL_WIKI | "
            "NARRATIVE_BOOK | THEMATIC | GENERAL"
        )
    )
    model_used: str
    session_id: str | None = None


class HealthResponse(BaseModel):
    """Response for GET /health."""

    status: Literal["ok", "degraded"]
    embed_model: str
    reranker_model: str
    supabase_connected: bool
    groq_connected: bool
