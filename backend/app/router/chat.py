"""
Dune Chatbot — Chat Router

Endpoints:
  POST /chat          → Full response (JSON)
  POST /chat/stream   → Streaming response (Server-Sent Events)

Pipeline per request:
  1. Classify intent (rules → LLM fallback)
  2. Retrieve candidates from Supabase (hybrid search)
  3. Rerank with cross-encoder
  4. Build context string
  5. Assemble Groq message list (system + history + context-augmented user msg)
  6. Call Groq → return answer
  7. Save turn to session memory
"""

from __future__ import annotations

import logging
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.config import get_settings
from app.state import app_state
from app.models.schemas import ChatRequest, ChatResponse, SourceReference
from app.services import (
    context_builder,
    intent_classifier,
    memory,
    reranker as reranker_service,
)
from app.services.llm_client import LLMClient
from app.services.retriever import Retriever

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter()

# ── Lazy-initialized service singletons ──────────────────────
# Created on first request (after lifespan has loaded the models)
_retriever: Retriever | None = None
_llm_client: LLMClient | None = None


def _get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever(app_state.supabase_client)
    return _retriever


def _get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


LITANY_TEXT = "I must not fear. Fear is the mind-killer. Fear is the little-death that brings obliteration. I will face my fear. I will permit it to pass over me and through me. And when it has gone past I will turn the inner eye to see its path. Where the fear has gone there will be nothing. Only I will remain."

# ──────────────────────────────────────────────────────────────
# POST /chat  — standard JSON response
# ──────────────────────────────────────────────────────────────

@router.post("", response_model=ChatResponse, summary="Ask the Dune Oracle")
async def chat(req: ChatRequest) -> ChatResponse:
    """
    Main conversational endpoint.

    - Detects intent and routes to the correct Supabase search RPC.
    - Maintains up to 5-message session history if session_id is provided.
    - Returns the answer, source references, and detected intent.
    """
    retriever = _get_retriever()
    llm_client = _get_llm_client()

    if "litany against fear" in req.message.strip().lower():
        if req.session_id:
            memory.add_turn(req.session_id, req.message, LITANY_TEXT)
        return ChatResponse(
            answer=LITANY_TEXT,
            sources=[],
            intent="QUOTE_REQUEST",
            model_used="hardcoded",
            session_id=req.session_id,
        )

    # ── 1. Intent classification ──────────────────────────────
    intent = await intent_classifier.classify_intent(
        req.message,
        groq_client=llm_client.client,
    )
    logger.info(f"Intent: {intent} | Query: {req.message[:80]!r}")

    # ── 2. Retrieve candidates ────────────────────────────────
    chunks = await retriever.retrieve(
        query=req.message,
        intent=intent,
        book_filter=req.book_filter,
        source_filter=req.source_filter,
    )

    if not chunks:
        logger.warning("No chunks retrieved. Answering from model knowledge only.")

    # ── 3. Rerank ─────────────────────────────────────────────
    top_chunks = await reranker_service.rerank(
        query=req.message,
        chunks=chunks,
        top_k=settings.retrieval_final_count,
    )

    # ── 4. Build context string ───────────────────────────────
    context = context_builder.build_context(top_chunks)
    user_message_with_context = context_builder.build_user_message_with_context(
        req.message, context
    )

    # ── 5. Assemble Groq messages (system + history + user) ───
    session_id = req.session_id
    groq_messages = memory.build_groq_messages(
        session_id=session_id,
        system_prompt=context_builder.SYSTEM_PROMPT,
        current_user_message=user_message_with_context,
    )

    # ── 6. Call Groq ──────────────────────────────────────────
    try:
        answer = await llm_client.complete(groq_messages)
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise HTTPException(status_code=503, detail="LLM service unavailable.")

    # ── 7. Save turn to memory ────────────────────────────────
    if session_id:
        memory.add_turn(session_id, req.message, answer)

    # ── 8. Build source references for response ───────────────
    sources = _chunks_to_sources(top_chunks)
    model_used = settings.groq_model_primary

    return ChatResponse(
        answer=answer,
        sources=sources,
        intent=intent,
        model_used=model_used,
        session_id=session_id,
    )


# ──────────────────────────────────────────────────────────────
# POST /chat/stream  — Server-Sent Events streaming
# ──────────────────────────────────────────────────────────────

@router.post("/stream", summary="Stream response from the Dune Oracle")
async def chat_stream(req: ChatRequest):
    """
    Streaming chat endpoint using Server-Sent Events (SSE).
    Yields tokens as they arrive from Groq.
    Client should handle 'text/event-stream' content type.
    """
    retriever = _get_retriever()
    llm_client = _get_llm_client()

    if "litany against fear" in req.message.strip().lower():
        async def litany_generator():
            yield f"data: {LITANY_TEXT}\n\n"
            if req.session_id:
                memory.add_turn(req.session_id, req.message, LITANY_TEXT)
            yield "data: [DONE]\n\n"

        return StreamingResponse(
            litany_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    intent = await intent_classifier.classify_intent(
        req.message,
        groq_client=llm_client.client,
    )
    chunks = await retriever.retrieve(
        query=req.message,
        intent=intent,
        book_filter=req.book_filter,
        source_filter=req.source_filter,
    )
    top_chunks = await reranker_service.rerank(
        query=req.message,
        chunks=chunks,
        top_k=settings.retrieval_final_count,
    )
    context = context_builder.build_context(top_chunks)
    user_message_with_context = context_builder.build_user_message_with_context(
        req.message, context
    )
    groq_messages = memory.build_groq_messages(
        session_id=req.session_id,
        system_prompt=context_builder.SYSTEM_PROMPT,
        current_user_message=user_message_with_context,
    )

    full_response_parts: list[str] = []

    async def event_generator():
        async for token in llm_client.stream_complete(groq_messages):
            full_response_parts.append(token)
            # SSE format: each event is "data: <content>\n\n"
            yield f"data: {token}\n\n"

        # Save complete response to memory after streaming ends
        if req.session_id and full_response_parts:
            memory.add_turn(
                req.session_id,
                req.message,
                "".join(full_response_parts),
            )

        # Signal stream end
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


# ──────────────────────────────────────────────────────────────
# POST /chat/session  — Create a new session
# ──────────────────────────────────────────────────────────────

@router.post("/session", summary="Create a new conversation session")
async def new_session():
    """Returns a fresh session_id for use in subsequent /chat calls."""
    session_id = memory.new_session()
    return {"session_id": session_id}


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────

def _chunks_to_sources(chunks) -> list[SourceReference]:
    """Map RetrievedChunk objects to SourceReference schema objects."""
    sources = []
    for chunk in chunks:
        if chunk.source_type == "wiki":
            sources.append(SourceReference(
                source_type="wiki",
                title=chunk.page_title or "Unknown",
                section=chunk.section,
                url=chunk.url,
            ))
        elif chunk.source_type in ("book", "quote"):
            sources.append(SourceReference(
                source_type="book",
                title=chunk.book_title or "Unknown",
                chapter=chunk.chapter,
                book_number=chunk.book_number,
                is_quote=chunk.is_quote,
            ))
    return sources
