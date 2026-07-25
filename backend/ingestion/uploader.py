"""
Dune Chatbot — Uploader
Handles batch inserts to Supabase.
"""

from __future__ import annotations

import logging
from typing import Any

from supabase import Client
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

logger = logging.getLogger(__name__)

class SupabaseUploader:
    def __init__(self, supabase_client: Client):
        self.db = supabase_client

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def upload_wiki_chunks(self, chunks: list[dict[str, Any]]) -> None:
        if not chunks:
            return
            
        try:
            self.db.table("wiki_chunks").upsert(
                chunks, on_conflict="page_id,chunk_index"
            ).execute()
        except Exception as e:
            logger.error(f"Failed to upload {len(chunks)} wiki chunks: {e}")
            raise

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def upload_book_chunks(self, chunks: list[dict[str, Any]]) -> None:
        if not chunks:
            return
            
        try:
            self.db.table("book_chunks").upsert(
                chunks, on_conflict="book_title,chunk_index"
            ).execute()
        except Exception as e:
            logger.error(f"Failed to upload {len(chunks)} book chunks: {e}")
            raise

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def upload_quotes(self, quotes: list[dict[str, Any]]) -> None:
        if not quotes:
            return
            
        try:
            self.db.table("quotes").upsert(quotes).execute()
        except Exception as e:
            logger.error(f"Failed to upload {len(quotes)} quotes: {e}")
            raise

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def log_ingestion(self, source: str, identifier: str, status: str, chunk_count: int = 0, error_msg: str | None = None) -> None:
        """
        Record ingestion status to prevent reprocessing.
        """
        data = {
            "source": source,
            "identifier": str(identifier),
            "status": status,
            "chunk_count": chunk_count,
        }
        if error_msg:
            data["error_msg"] = error_msg
            
        try:
            self.db.table("ingestion_log").upsert(
                data, on_conflict="source,identifier"
            ).execute()
        except Exception as e:
            logger.warning(f"Failed to update ingestion log for {identifier}: {e}")
