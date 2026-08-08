"""
Dune Chatbot — Cross-Encoder Reranker

Takes the candidate pool from the retriever and reranks it using
cross-encoder/ms-marco-MiniLM-L-6-v2 (22M params, fast on CPU).

The cross-encoder jointly encodes (query, passage) pairs for a
relevance score — much more accurate than embedding similarity alone.
"""

from __future__ import annotations

import logging
import httpx
from app.services.retriever import RetrievedChunk
from app.config import get_settings

settings = get_settings()

logger = logging.getLogger(__name__)


async def rerank(
    query: str,
    chunks: list[RetrievedChunk],
    top_k: int = 5,
) -> list[RetrievedChunk]:
    """
    Reranker disabled per user request. 
    Bypasses the cross-encoder and returns chunks sorted by RRF score.
    """
    if not chunks:
        return []

    # Bypassed reranker, return top_k chunks based on original RRF score
    return sorted(chunks, key=lambda c: c.rrf_score, reverse=True)[:top_k]
