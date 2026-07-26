"""
Dune Chatbot — Voice Router

REST endpoints for the voice chat system:
  POST /voice/token   → Generate a LiveKit room JWT for the frontend client
  GET  /voice/health  → Check if LiveKit credentials are configured
"""

from __future__ import annotations

import uuid
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter()


# ──────────────────────────────────────────────
# Schemas
# ──────────────────────────────────────────────

class TokenRequest(BaseModel):
    """Request body for generating a LiveKit room token."""
    room_name: str | None = None   # auto-generated if not provided
    identity: str | None = None    # user identifier, auto-generated if not provided
    name: str | None = None        # display name shown in the room


class TokenResponse(BaseModel):
    """LiveKit room token + connection metadata."""
    token: str
    room_name: str
    identity: str
    livekit_url: str


# ──────────────────────────────────────────────
# POST /voice/token
# ──────────────────────────────────────────────

@router.post("/token", response_model=TokenResponse, summary="Generate LiveKit room token")
async def get_voice_token(req: TokenRequest) -> TokenResponse:
    """
    Generate a signed LiveKit JWT that allows the frontend to join a voice room.
    The agent worker is pre-configured (via LiveKit Cloud dashboard) to auto-join
    any room that a participant enters.

    The frontend passes this token to the LiveKit JS SDK to establish a
    WebRTC connection.
    """
    if not settings.livekit_api_key or not settings.livekit_api_secret:
        raise HTTPException(
            status_code=503,
            detail="LiveKit credentials not configured. Set LIVEKIT_API_KEY and LIVEKIT_API_SECRET.",
        )
    if not settings.livekit_url:
        raise HTTPException(
            status_code=503,
            detail="LIVEKIT_URL not configured.",
        )

    try:
        from livekit import api as lk_api

        room_name = req.room_name or f"dune-voice-{uuid.uuid4().hex[:8]}"
        identity = req.identity or f"user-{uuid.uuid4().hex[:6]}"
        display_name = req.name or "Traveler"

        token = (
            lk_api.AccessToken(
                api_key=settings.livekit_api_key,
                api_secret=settings.livekit_api_secret,
            )
            .with_identity(identity)
            .with_name(display_name)
            .with_grants(
                lk_api.VideoGrants(
                    room_join=True,
                    room=room_name,
                    can_publish=True,
                    can_subscribe=True,
                )
            )
            .to_jwt()
        )

        logger.info(f"Generated voice token for room={room_name!r} identity={identity!r}")
        return TokenResponse(
            token=token,
            room_name=room_name,
            identity=identity,
            livekit_url=settings.livekit_url,
        )

    except Exception as e:
        logger.error(f"Token generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Token generation failed: {e}")


# ──────────────────────────────────────────────
# GET /voice/health
# ──────────────────────────────────────────────

@router.get("/health", summary="Voice system health check")
async def voice_health():
    """
    Returns the current configuration status of the LiveKit voice system.
    Frontend can poll this before showing the voice UI.
    """
    configured = bool(
        settings.livekit_api_key
        and settings.livekit_api_secret
        and settings.livekit_url
    )
    return {
        "voice_enabled": configured,
        "livekit_url": settings.livekit_url if configured else None,
        "livekit_configured": configured,
        "stt_provider": "groq-whisper",
        "tts_provider": "groq-orpheus",
        "llm_model": settings.voice_llm_model,
    }
