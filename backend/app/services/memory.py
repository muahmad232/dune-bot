"""
Dune Chatbot — Conversation Memory

Implements a sliding window of up to N message pairs (user + assistant).
Sessions are stored in-process (dict). For production, swap the store
for a Redis or Supabase-backed session table.

Structure per session:
    [
        {"role": "user",      "content": "..."},
        {"role": "assistant", "content": "..."},
        ...  (up to max_messages * 2 entries)
    ]
"""

from __future__ import annotations

import uuid
from collections import deque
from typing import TypedDict

from app.config import get_settings

settings = get_settings()

# ── Types ─────────────────────────────────────────────────────

class Message(TypedDict):
    role: str      # "user" | "assistant" | "system"
    content: str


# ── In-process session store ──────────────────────────────────
# Maps session_id -> deque of Message dicts
# Max entries per session: max_messages * 2 (user + assistant pairs)
_sessions: dict[str, deque[Message]] = {}

_MAX_ENTRIES = settings.memory_max_messages * 2   # e.g. 5 pairs = 10 entries


def new_session() -> str:
    """Create a new session and return its UUID."""
    session_id = str(uuid.uuid4())
    _sessions[session_id] = deque(maxlen=_MAX_ENTRIES)
    return session_id


def get_history(session_id: str) -> list[Message]:
    """
    Return the message history for a session as a plain list.
    Returns an empty list if the session doesn't exist (graceful degradation).
    """
    if session_id not in _sessions:
        _sessions[session_id] = deque(maxlen=_MAX_ENTRIES)
    return list(_sessions[session_id])


def add_turn(session_id: str, user_message: str, assistant_message: str) -> None:
    """
    Append a user+assistant turn to the session.
    The deque automatically drops the oldest pair when max is exceeded.
    """
    if session_id not in _sessions:
        _sessions[session_id] = deque(maxlen=_MAX_ENTRIES)

    _sessions[session_id].append({"role": "user",      "content": user_message})
    _sessions[session_id].append({"role": "assistant", "content": assistant_message})


def clear_session(session_id: str) -> None:
    """Clear all history for a session (e.g. on user request)."""
    _sessions.pop(session_id, None)


def build_groq_messages(
    session_id: str | None,
    system_prompt: str,
    current_user_message: str,
) -> list[Message]:
    """
    Assemble the full message list to send to Groq:
      [system] + [history] + [current user message]

    If session_id is None (stateless), only system + current message are included.
    """
    messages: list[Message] = [{"role": "system", "content": system_prompt}]

    if session_id:
        history = get_history(session_id)
        messages.extend(history)

    messages.append({"role": "user", "content": current_user_message})
    return messages
