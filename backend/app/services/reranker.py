"""
Dune Chatbot — Cross-Encoder Reranker

Takes the candidate pool from the retriever and reranks it using
cross-encoder/ms-marco-MiniLM-L-6-v2 (22M params, fast on CPU).

The cross-encoder jointly encodes (query, passage) pairs for a
relevance score — much more accurate than embedding similarity alone.
"""

from __future__ import annotations

import logging
from app.services.retriever import RetrievedChunk

logger = logging.getLogger(__name__)


def rerank(
    query: str,
    chunks: list[RetrievedChunk],
    reranker,                        # cross-encoder model from app_state
    top_k: int = 5,
) -> list[RetrievedChunk]:
    """
    Rerank retrieved chunks using the cross-encoder model.

    Args:
        query: The original user question.
        chunks: Candidate pool from the retriever.
        reranker: CrossEncoder model instance (loaded at startup).
        top_k: Number of chunks to return after reranking.

    Returns:
        Top-k chunks ordered by cross-encoder relevance score (descending).
    """
    if not chunks:
        return []

    # If fewer candidates than top_k, return all as-is
    if len(chunks) <= top_k:
        return chunks

    # Build (query, passage) pairs for the cross-encoder
    pairs = [(query, chunk.text) for chunk in chunks]

    try:
        scores = reranker.predict(pairs)
    except Exception as e:
        logger.warning(f"Reranker failed: {e}. Returning top-{top_k} by RRF score.")
        return sorted(chunks, key=lambda c: c.rrf_score, reverse=True)[:top_k]

    # Attach scores and sort
    scored = sorted(
        zip(scores, chunks),
        key=lambda x: x[0],
        reverse=True,
    )

    top_chunks = [chunk for _, chunk in scored[:top_k]]
    logger.debug(
        f"Reranked {len(chunks)} candidates → top {top_k}. "
        f"Top score: {scored[0][0]:.4f}"
    )
    return top_chunks
