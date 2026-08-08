"""
Dune Chatbot — Supabase Retriever

Calls the appropriate Supabase RPC function based on intent,
then expands context using related_chunk_ids for richer retrieval.

Pipeline per call:
  1. Embed the query using BGE-small (ONNX)
  2. Call the correct RPC (wiki_hybrid_search / book_hybrid_search / quote_search)
  3. Expand: for each top result, fetch its related_chunk_ids neighbours
  4. Return the deduplicated candidate pool for the reranker
"""

from __future__ import annotations

import logging
import httpx
from dataclasses import dataclass
from typing import Any

from app.config import get_settings
from app.services.intent_classifier import Intent

logger = logging.getLogger(__name__)
settings = get_settings()

# BGE-small query instruction prefix (v1.5 best practice for retrieval)
_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


@dataclass
class RetrievedChunk:
    """Unified representation for any retrieved chunk (wiki, book, or quote)."""
    id: int
    source_type: str          # "wiki" | "book" | "quote"
    text: str
    page_title: str | None = None      # wiki only
    section: str | None = None         # wiki only
    url: str | None = None             # wiki only
    categories: list[str] | None = None
    book_title: str | None = None      # book/quote only
    book_number: int | None = None
    chapter: str | None = None
    is_quote: bool = False
    speaker: str | None = None         # quote only
    rrf_score: float = 0.0
    related_chunk_ids: list[int] | None = None


class Retriever:
    """
    Handles all Supabase retrieval logic.
    Instantiated once at startup via the lifespan and stored in app_state.
    """

    def __init__(self, supabase_client):
        self.db = supabase_client

    async def _embed_query(self, query: str) -> list[float]:
        """Embed the query with BGE-small's retrieval instruction prefix using Hugging Face API."""
        # Use the newer router URL which handles DNS reliably and supports BAAI/bge-small-en-v1.5 natively
        api_url = f"https://router.huggingface.co/hf-inference/models/{settings.embed_model}"
        headers = {"Authorization": f"Bearer {settings.hf_api_key}"}
        payload = {"inputs": _QUERY_PREFIX + query}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(api_url, headers=headers, json=payload, timeout=30.0)
                response.raise_for_status()
                result = response.json()
                
                # HF Inference API might return 1D, 2D, or 3D lists depending on model config
                if isinstance(result, list) and len(result) > 0 and isinstance(result[0], list):
                    if isinstance(result[0][0], list):
                        return result[0][0]  # 3D array -> return first token of first sequence
                    return result[0]         # 2D array -> return first sequence
                return result                # 1D array -> return as is

            except Exception as e:
                logger.error(f"Hugging Face embedding API failed: {e}")
                # Fallback to zero vector if embedding fails so system doesn't crash completely
                return [0.0] * 384

    async def retrieve(
        self,
        query: str,
        intent: Intent,
        book_filter: int | None = None,
        source_filter: str | None = None,
        candidate_count: int | None = None,
    ) -> list[RetrievedChunk]:
        """
        Main retrieval entry point. Dispatches to the correct search strategy.

        Args:
            query: User's natural language query.
            intent: Classified intent from intent_classifier.
            book_filter: Optional book number (1-6) to restrict book search.
            source_filter: "wiki" | "book" | "both" | None (auto).
            candidate_count: Number of candidates to fetch (before reranking).

        Returns:
            List of RetrievedChunk, deduplicated, ready for reranking.
        """
        n = candidate_count or settings.retrieval_candidate_count
        
        # ── Query Expansion for generic series questions ──────
        search_query = query
        ql = query.lower()
        if ("each book" in ql or "all books" in ql or "the books" in ql or "list of books" in ql) and ("dune" in ql or "series" in ql):
            search_query += " Dune, Dune Messiah, Children of Dune, God Emperor of Dune, Heretics of Dune, Chapterhouse: Dune."

        query_embedding = await self._embed_query(search_query)
        chunks: list[RetrievedChunk] = []

        # ── Quote intent: search quotes table ─────────────────
        if intent == "QUOTE_REQUEST":
            chunks = await self._search_quotes(search_query, query_embedding, n)
            # Supplement with book chunks if too few quotes found
            if len(chunks) < 3:
                # Fetch more book chunks to increase chances of finding quotes
                book_chunks = await self._search_books(
                    search_query, query_embedding, n * 2, book_filter
                )
                # Ensure we only supplement with chunks that are explicitly marked as quotes
                book_quote_chunks = [c for c in book_chunks if c.is_quote]
                chunks.extend(book_quote_chunks[: (n - len(chunks))])

        # ── Narrative intent: books first ─────────────────────
        elif intent == "NARRATIVE_BOOK" or source_filter == "book":
            chunks = await self._search_books(search_query, query_embedding, n, book_filter)
            if source_filter != "book":
                wiki_chunks = await self._search_wiki(search_query, query_embedding, n // 2)
                chunks.extend(wiki_chunks)

        # ── Factual intent: wiki first ────────────────────────
        elif intent == "FACTUAL_WIKI" or source_filter == "wiki":
            chunks = await self._search_wiki(search_query, query_embedding, n)
            if source_filter != "wiki":
                book_chunks = await self._search_books(
                    search_query, query_embedding, n // 2, book_filter
                )
                chunks.extend(book_chunks)

        # ── Thematic or General: both sources, equal weight ───
        else:
            wiki_chunks = await self._search_wiki(search_query, query_embedding, n)
            book_chunks = await self._search_books(
                search_query, query_embedding, n, book_filter
            )
            chunks = wiki_chunks + book_chunks

        # ── Context expansion via related_chunk_ids ───────────
        chunks = await self._expand_with_related(chunks, intent)

        # ── Deduplicate by (source_type, id) ─────────────────
        seen: set[tuple[str, int]] = set()
        deduped: list[RetrievedChunk] = []
        for c in chunks:
            key = (c.source_type, c.id)
            if key not in seen:
                seen.add(key)
                deduped.append(c)

        logger.debug(
            f"Retrieved {len(deduped)} unique candidates "
            f"(intent={intent}, query={query[:60]!r})"
        )
        return deduped

    # ──────────────────────────────────────────────────────────
    # Private search methods
    # ──────────────────────────────────────────────────────────

    async def _search_wiki(
        self, query: str, embedding: list[float], n: int
    ) -> list[RetrievedChunk]:
        try:
            response = self.db.rpc(
                "wiki_hybrid_search",
                {
                    "query_text": query,
                    "query_embedding": embedding,
                    "match_count": n,
                },
            ).execute()
            return [self._row_to_wiki_chunk(row) for row in (response.data or [])]
        except Exception as e:
            logger.error(f"wiki_hybrid_search RPC failed: {e}")
            return []

    async def _search_books(
        self,
        query: str,
        embedding: list[float],
        n: int,
        book_filter: int | None = None,
    ) -> list[RetrievedChunk]:
        try:
            params: dict[str, Any] = {
                "query_text": query,
                "query_embedding": embedding,
                "match_count": n,
            }
            if book_filter:
                params["filter_book"] = book_filter
            response = self.db.rpc("book_hybrid_search", params).execute()
            return [self._row_to_book_chunk(row) for row in (response.data or [])]
        except Exception as e:
            logger.error(f"book_hybrid_search RPC failed: {e}")
            return []

    async def _search_quotes(
        self, query: str, embedding: list[float], n: int
    ) -> list[RetrievedChunk]:
        """Extract speaker name from query for targeted quote search."""
        # Simple heuristic: look for "by X" or "from X" after quote keywords
        speaker_match = __import__("re").search(
            r"\b(?:by|from|of|said by)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            query,
        )
        speaker = speaker_match.group(1) if speaker_match else None
        try:
            params: dict[str, Any] = {
                "query_text": query,
                "query_embedding": embedding,
                "match_count": n,
            }
            if speaker:
                params["filter_speaker"] = speaker
            response = self.db.rpc("quote_search", params).execute()
            return [self._row_to_quote_chunk(row) for row in (response.data or [])]
        except Exception as e:
            logger.error(f"quote_search RPC failed: {e}")
            return []

    async def _expand_with_related(
        self, chunks: list[RetrievedChunk], intent: Intent
    ) -> list[RetrievedChunk]:
        """
        Fetch the related_chunk_ids of the top-5 results to add context neighbours.
        Only expands wiki chunks (book narrative context is better via adjacent chunks).
        Caps expansion at 5 extra chunks to control token budget.
        """
        if intent == "QUOTE_REQUEST":
            return chunks   # quotes don't need expansion

        expansion_ids: list[int] = []
        for chunk in chunks[:5]:
            if chunk.source_type == "wiki" and chunk.related_chunk_ids:
                expansion_ids.extend(chunk.related_chunk_ids[:2])  # max 2 per chunk

        if not expansion_ids:
            return chunks

        # Deduplicate expansion IDs against already-retrieved IDs
        existing_ids = {c.id for c in chunks if c.source_type == "wiki"}
        new_ids = [i for i in set(expansion_ids) if i not in existing_ids][:5]

        if not new_ids:
            return chunks

        try:
            response = (
                self.db.table("wiki_chunks")
                .select("id, page_title, section, chunk_text, url, categories, related_chunk_ids")
                .in_("id", new_ids)
                .execute()
            )
            extra = [
                self._row_to_wiki_chunk({**row, "rrf_score": 0.0, "semantic_rank": 999, "keyword_rank": 999})
                for row in (response.data or [])
            ]
            return chunks + extra
        except Exception as e:
            logger.warning(f"Related chunk expansion failed: {e}")
            return chunks

    # ──────────────────────────────────────────────────────────
    # Row → dataclass mappers
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def _row_to_wiki_chunk(row: dict) -> RetrievedChunk:
        return RetrievedChunk(
            id=row["id"],
            source_type="wiki",
            text=row["chunk_text"],
            page_title=row.get("page_title"),
            section=row.get("section"),
            url=row.get("url"),
            categories=row.get("categories", []),
            related_chunk_ids=row.get("related_chunk_ids", []),
            rrf_score=row.get("rrf_score", 0.0),
        )

    @staticmethod
    def _row_to_book_chunk(row: dict) -> RetrievedChunk:
        return RetrievedChunk(
            id=row["id"],
            source_type="book",
            text=row["chunk_text"],
            book_title=row.get("book_title"),
            book_number=row.get("book_number"),
            chapter=row.get("chapter"),
            is_quote=row.get("is_quote", False),
            related_chunk_ids=row.get("related_chunk_ids", []),
            rrf_score=row.get("rrf_score", 0.0),
        )

    @staticmethod
    def _row_to_quote_chunk(row: dict) -> RetrievedChunk:
        return RetrievedChunk(
            id=row["id"],
            source_type="quote",
            text=row["quote_text"],
            speaker=row.get("speaker"),
            book_title=row.get("book_title"),
            book_number=row.get("book_number"),
            chapter=row.get("chapter"),
            is_quote=True,
            rrf_score=row.get("rrf_score", 0.0),
        )
