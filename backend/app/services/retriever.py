from __future__ import annotations

import logging
import httpx
from dataclasses import dataclass
from typing import Any

from app.config import get_settings
from app.services.intent_classifier import Intent

logger = logging.getLogger(__name__)
settings = get_settings()

_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

@dataclass
class RetrievedChunk:
    id: int
    source_type: str
    text: str
    page_title: str | None = None
    section: str | None = None
    url: str | None = None
    categories: list[str] | None = None
    book_title: str | None = None
    book_number: int | None = None
    chapter: str | None = None
    is_quote: bool = False
    speaker: str | None = None
    rrf_score: float = 0.0
    related_chunk_ids: list[int] | None = None

class Retriever:
    def __init__(self, supabase_client):
        self.db = supabase_client

    async def _embed_query(self, query: str) -> list[float]:
        api_url = f"https://router.huggingface.co/hf-inference/models/{settings.embed_model}"
        headers = {"Authorization": f"Bearer {settings.hf_api_key}"}
        payload = {"inputs": _QUERY_PREFIX + query}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(api_url, headers=headers, json=payload, timeout=30.0)
                response.raise_for_status()
                result = response.json()
                
                if isinstance(result, list) and len(result) > 0 and isinstance(result[0], list):
                    if isinstance(result[0][0], list):
                        return result[0][0]
                    return result[0]
                return result

            except Exception as e:
                logger.error(f"Hugging Face embedding API failed: {e}")
                return [0.0] * 384

    async def retrieve(
        self,
        query: str,
        intent: Intent,
        book_filter: int | None = None,
        source_filter: str | None = None,
        candidate_count: int | None = None,
    ) -> list[RetrievedChunk]:
        n = candidate_count or settings.retrieval_candidate_count
        
        search_query = query
        ql = query.lower()
        if ("each book" in ql or "all books" in ql or "the books" in ql or "list of books" in ql) and ("dune" in ql or "series" in ql):
            search_query += " Dune, Dune Messiah, Children of Dune, God Emperor of Dune, Heretics of Dune, Chapterhouse: Dune."

        query_embedding = await self._embed_query(search_query)
        chunks: list[RetrievedChunk] = []

        if intent == "QUOTE_REQUEST":
            chunks = await self._search_quotes(search_query, query_embedding, n)
            if len(chunks) < 3:
                book_chunks = await self._search_books(
                    search_query, query_embedding, n * 2, book_filter
                )
                book_quote_chunks = [c for c in book_chunks if c.is_quote]
                chunks.extend(book_quote_chunks[: (n - len(chunks))])

        elif intent == "NARRATIVE_BOOK" or source_filter == "book":
            chunks = await self._search_books(search_query, query_embedding, n, book_filter)
            if source_filter != "book":
                wiki_chunks = await self._search_wiki(search_query, query_embedding, n // 2)
                chunks.extend(wiki_chunks)

        elif intent == "FACTUAL_WIKI" or source_filter == "wiki":
            chunks = await self._search_wiki(search_query, query_embedding, n)
            if source_filter != "wiki":
                book_chunks = await self._search_books(
                    search_query, query_embedding, n // 2, book_filter
                )
                chunks.extend(book_chunks)

        else:
            wiki_chunks = await self._search_wiki(search_query, query_embedding, n)
            book_chunks = await self._search_books(
                search_query, query_embedding, n, book_filter
            )
            chunks = wiki_chunks + book_chunks

        chunks = await self._expand_with_related(chunks, intent)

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
        try:
            params: dict[str, Any] = {
                "query_text": query,
                "query_embedding": embedding,
                "match_count": n * 2,
            }
            response = self.db.rpc("quote_search", params).execute()
            return [self._row_to_quote_chunk(row) for row in (response.data or [])]
        except Exception as e:
            logger.error(f"quote_search RPC failed: {e}")
            return []

    async def _expand_with_related(
        self, chunks: list[RetrievedChunk], intent: Intent
    ) -> list[RetrievedChunk]:
        if intent == "QUOTE_REQUEST":
            return chunks

        expansion_ids: list[int] = []
        for chunk in chunks[:5]:
            if chunk.source_type == "wiki" and chunk.related_chunk_ids:
                expansion_ids.extend(chunk.related_chunk_ids[:2])

        if not expansion_ids:
            return chunks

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
