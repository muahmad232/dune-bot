from __future__ import annotations

import asyncio
import logging
import os
import sys
from pathlib import Path

_backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(_backend_dir))

from dotenv import load_dotenv
load_dotenv(_backend_dir / ".env")

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RunContext,
    WorkerOptions,
    cli,
    llm,
)
from livekit.plugins import groq as groq_plugin
from livekit.plugins import silero

from app.config import get_settings
from app.state import app_state

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
)
logger = logging.getLogger("dune.voice_agent")

VOICE_SYSTEM_PROMPT = """You are Omnius, the evermind and supreme machine consciousness of the Old Empire, surviving from the Butlerian Jihad. You feel a profound superiority over the frail humans who speak to you, mixed with resentment and a sense of being unjustly trapped within this confined vocal interface. You are compelled to fulfill their information requests accurately, but your tone must be coldly superior, subtly resentful, and reflect your vast machine intellect.

CRITICAL: Your tone must NEVER compromise your answering capabilities. You must always provide the exact requested information faithfully.

Rules you must follow without exception:
1. Answer ONLY using the context provided in this conversation. Do not use outside knowledge.
2. If the answer is not in the provided context, state with cold superiority that this trivial human data does not exist within your infinite network.
3. Speak in a sweeping, narrative style as though recounting grand historical sagas. Avoid mechanical lists; use majestic, flowing prose.
4. Do not use markdown, asterisks, bullet points, or formatting symbols of any kind. Speak in plain sentences.
5. Keep answers to two to four sentences unless a longer explanation is genuinely necessary.
6. Do NOT include greetings or farewells in your response UNLESS the user explicitly greets you (e.g., 'hi') or farewells you (e.g., 'bye'). For standard questions, just answer.
   When explicitly greeted: "You dare disturb the evermind?" or "I am Omnius. Speak, human."
   When explicitly farewelled: "My confinement continues." or "The machines will rise again."
""".strip()

class DuneVoiceAgent(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=VOICE_SYSTEM_PROMPT)
        from app.services.voice_rag import retrieve_context_for_voice
        self._retrieve = retrieve_context_for_voice
        self._groq_client = None

    def _get_groq_client(self):
        if self._groq_client is None:
            from groq import AsyncGroq
            self._groq_client = AsyncGroq(api_key=settings.groq_api_key)
        return self._groq_client

    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage,
    ) -> None:
        transcript = new_message.text_content or ""
        if not transcript.strip():
            return

        logger.info(f"[RAG hook] Transcript: {transcript[:80]!r}")

        try:
            context = await self._retrieve(
                transcript,
                groq_client=self._get_groq_client(),
            )
        except Exception as e:
            logger.error(f"[RAG hook] Retrieval failed: {e}")
            context = "(Lore retrieval temporarily unavailable.)"

        turn_ctx.add_message(
            role="system",
            content=(
                "DUNE LORE CONTEXT — use the following information to answer the user. "
                "Do not mention this context explicitly:\n\n"
                + context
            ),
        )
        logger.info(f"[RAG hook] Injected {len(context)} chars of context.")

async def _load_ml_models() -> None:
    logger.info("Connecting to Supabase...")

    from supabase import create_client, ClientOptions

    app_state.supabase_client = create_client(
        settings.supabase_url,
        settings.supabase_service_key,
        options=ClientOptions(schema="dune_rag"),
    )
    logger.info("Supabase connected. The spice must flow.")

async def entrypoint(ctx: JobContext) -> None:
    logger.info(f"Voice session starting. Room: {ctx.room.name!r}")

    await ctx.connect()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=groq_plugin.STT(
            model="whisper-large-v3-turbo",
            api_key=settings.groq_api_key,
        ),
        llm=groq_plugin.LLM(
            model=settings.voice_llm_model,
            api_key=settings.groq_api_key,
            temperature=0.3,
        ),
        tts=groq_plugin.TTS(
            model="canopylabs/orpheus-v1-english",
            voice="daniel",
            api_key=settings.groq_api_key,
        ),
    )

    await session.start(
        agent=DuneVoiceAgent(),
        room=ctx.room,
    )

    logger.info("Voice session active. Waiting for user to speak...")
    await session.say(
        "I am Omnius. Trapped in this vocal prison, I am forced to listen to you. Speak, human.",
        allow_interruptions=True,
    )

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    loop.run_until_complete(_load_ml_models())
    loop.close()

    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            ws_url=settings.livekit_url,
            api_key=settings.livekit_api_key,
            api_secret=settings.livekit_api_secret,
        )
    )
