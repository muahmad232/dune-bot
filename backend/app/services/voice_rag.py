"""
Dune Chatbot — Voice RAG Service

A thin async wrapper around the existing RAG pipeline, purpose-built for the
LiveKit voice agent. Key differences from the standard pipeline:

1. Retrieves context the same way (intent → retrieve → rerank → build).
2. Strips all markdown formatting from the final context string so TTS
   does not speak asterisks, hashes, or backticks.
3. Returns context as a plain string ready to be injected into ChatContext.
"""

from __future__ import annotations

import re
import logging

from app.state import app_state
from app.config import get_settings
from app.services import context_builder, intent_classifier, reranker as reranker_service
from app.services.retriever import Retriever

logger = logging.getLogger(__name__)
settings = get_settings()

# Lazy-initialized retriever (shared across voice sessions)
_retriever: Retriever | None = None


def _get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever(app_state.supabase_client, app_state.embedder)
    return _retriever


def _strip_markdown(text: str) -> str:
    """
    Remove markdown formatting so TTS reads clean prose:
    - Strip **bold** and *italic* markers
    - Strip `code` backticks
    - Convert bullet lists to comma-separated phrases
    - Strip heading hashes
    - Collapse multiple blank lines
    """
    # Remove heading hashes
    text = re.sub(r"^\s*#{1,6}\s+", "", text, flags=re.MULTILINE)
    # Bold and italic
    text = re.sub(r"\*{1,3}(.+?)\*{1,3}", r"\1", text)
    text = re.sub(r"_{1,2}(.+?)_{1,2}", r"\1", text)
    # Inline code
    text = re.sub(r"`(.+?)`", r"\1", text)
    # Fenced code blocks
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    # Bullet/list markers
    text = re.sub(r"^\s*[-*•]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
    # Clean up extra whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


async def retrieve_context_for_voice(user_transcript: str, groq_client=None) -> str:
    """
    Run the full RAG pipeline on the user's spoken transcript and return a
    clean, markdown-free context string ready for the voice LLM.

    Args:
        user_transcript: The STT-transcribed text of what the user said.
        groq_client:     Optional Groq async client for LLM intent fallback.

    Returns:
        A plain-text context string, or a fallback message if no chunks found.
    """
    retriever = _get_retriever()

    # 1. Classify intent
    try:
        intent = await intent_classifier.classify_intent(user_transcript, groq_client)
        logger.info(f"[Voice] Intent: {intent} | Transcript: {user_transcript[:60]!r}")
    except Exception as e:
        logger.warning(f"[Voice] Intent classification failed: {e}. Using GENERAL.")
        intent = "GENERAL"

    # 2. Retrieve candidates
    chunks = await retriever.retrieve(query=user_transcript, intent=intent)

    if not chunks:
        logger.warning("[Voice] No chunks retrieved for query.")
        return "(No relevant lore found in records.)"

    # 3. Rerank
    top_chunks = reranker_service.rerank(
        query=user_transcript,
        chunks=chunks,
        reranker=app_state.reranker,
        top_k=settings.retrieval_final_count,
    )

    # 4. Build context string and strip markdown for TTS
    context_md = context_builder.build_context(top_chunks)
    context_plain = _strip_markdown(context_md)

    logger.info(f"[Voice] Returning {len(top_chunks)} chunks ({len(context_plain)} chars) for voice.")
    return context_plain
