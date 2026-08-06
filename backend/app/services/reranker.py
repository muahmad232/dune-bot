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
    Rerank retrieved chunks using the cross-encoder model via Hugging Face API.

    Args:
        query: The original user question.
        chunks: Candidate pool from the retriever.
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
    pairs = [{"text": query, "text_pair": chunk.text} for chunk in chunks]
    
    api_url = f"https://api-inference.huggingface.co/models/{settings.reranker_model}"
    headers = {"Authorization": f"Bearer {settings.hf_api_key}"}
    payload = {"inputs": pairs}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(api_url, headers=headers, json=payload, timeout=30.0)
            response.raise_for_status()
            results = response.json()
            # HF Text Classification returns a list of lists of dicts e.g., [[{"label": "LABEL_0", "score": 0.9}]]
            # Or just a list of dicts. Typically cross-encoders return a list of dicts with 'score'.
            # We will extract the score for each pair.
            scores = [result["score"] if isinstance(result, dict) else result[0]["score"] for result in results]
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
