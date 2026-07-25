"""
Dune Chatbot — Groq LLM Client

Thin async wrapper around the Groq Python SDK.
Supports both regular and streaming responses.
Implements automatic model fallback: if primary model fails, retries with fallback.
"""

from __future__ import annotations

import logging
from typing import AsyncIterator

from groq import AsyncGroq
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMClient:
    """
    Async Groq LLM client with primary/fallback model support.
    Instantiated at startup via the lifespan context.
    """

    def __init__(self):
        self.client = AsyncGroq(api_key=settings.groq_api_key)
        self.primary_model = settings.groq_model_primary
        self.fallback_model = settings.groq_model_fallback

    @retry(
        stop=stop_after_attempt(2),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def complete(
        self,
        messages: list[dict],
        model: str | None = None,
        stream: bool = False,
    ) -> str:
        """
        Send messages to Groq and return the full completion string.
        Tries primary model; on failure, falls back to smaller model.

        Args:
            messages: Full message list [system, history..., user].
            model: Override model name (optional).
            stream: If True, use streaming (see stream_complete()).

        Returns:
            Complete assistant response text.
        """
        chosen_model = model or self.primary_model
        try:
            response = await self.client.chat.completions.create(
                model=chosen_model,
                messages=messages,
                max_tokens=settings.groq_max_tokens,
                temperature=settings.groq_temperature,
            )
            content = response.choices[0].message.content
            logger.debug(f"Groq [{chosen_model}] tokens used: {response.usage.total_tokens}")
            return content
        except Exception as e:
            if chosen_model == self.primary_model:
                logger.warning(
                    f"Primary model {self.primary_model!r} failed: {e}. "
                    f"Retrying with fallback {self.fallback_model!r}."
                )
                return await self.complete(messages, model=self.fallback_model)
            raise

    async def stream_complete(
        self,
        messages: list[dict],
    ) -> AsyncIterator[str]:
        """
        Stream tokens from Groq as they arrive.
        Yields text delta strings.

        Usage in FastAPI SSE:
            async for token in llm_client.stream_complete(messages):
                yield f"data: {token}\\n\\n"
        """
        chosen_model = self.primary_model
        try:
            stream = await self.client.chat.completions.create(
                model=chosen_model,
                messages=messages,
                max_tokens=settings.groq_max_tokens,
                temperature=settings.groq_temperature,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        except Exception as e:
            logger.warning(
                f"Streaming with {chosen_model!r} failed: {e}. "
                "Falling back to non-streaming with fallback model."
            )
            # Yield the complete response as a single chunk on stream failure
            result = await self.complete(messages, model=self.fallback_model)
            yield result
