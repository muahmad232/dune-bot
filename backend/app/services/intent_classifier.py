"""
Dune Chatbot — Intent Classifier

Classifies user queries into one of 5 intents to route retrieval correctly.

INTENT MAP:
  QUOTE_REQUEST   → Retrieve from quotes table (inline, no separate endpoint)
  FACTUAL_WIKI    → wiki_hybrid_search with higher keyword weight
  NARRATIVE_BOOK  → book_hybrid_search with higher semantic weight
  THEMATIC        → Both wiki + book search, merge results
  GENERAL         → wiki_hybrid_search (default)

Classification strategy:
  1. Fast rule-based pass (regex signals) — handles ~90% of queries instantly
  2. If ambiguous, call Groq with a single-token JSON classification prompt
"""

from __future__ import annotations

import re
import logging
from typing import Literal

logger = logging.getLogger(__name__)

Intent = Literal[
    "QUOTE_REQUEST",
    "FACTUAL_WIKI",
    "NARRATIVE_BOOK",
    "THEMATIC",
    "GENERAL",
]

# ──────────────────────────────────────────────
# Rule-based signal patterns
# ──────────────────────────────────────────────

_QUOTE_PATTERNS = re.compile(
    r"\b(quote|quotes|said|saying|wrote|words of|epigraph|wisdom|mantra"
    r"|motto|passage|line from|phrase)\b",
    re.IGNORECASE,
)

_NARRATIVE_PATTERNS = re.compile(
    r"\b(happens?|plot|scene|chapter|storyline|narrative|events? in|takes? place"
    r"|beginning of|end of|battle of|betrayal|journey|what (did|does|happened))\b",
    re.IGNORECASE,
)

_FACTUAL_PATTERNS = re.compile(
    r"\b(who is|what is|where is|describe|explain|tell me about|define"
    r"|meaning of|origin of|history of|relationship between|role of|function of)\b",
    re.IGNORECASE,
)

_THEMATIC_PATTERNS = re.compile(
    r"\b(theme|symbol|symbolism|philosophy|allegory|metaphor|represent"
    r"|message|commentary|critique|deeper meaning|Herbert.*said|Herbert.*meant)\b",
    re.IGNORECASE,
)

# ──────────────────────────────────────────────
# RRF weight profiles per intent
# These weight the semantic vs keyword contribution in Supabase RPCs.
# (Not directly used in SQL — applied at retrieval merge time in retriever.py)
# ──────────────────────────────────────────────

INTENT_WEIGHTS: dict[Intent, dict[str, float]] = {
    "QUOTE_REQUEST":  {"semantic": 0.5, "keyword": 0.5},   # balanced for quotes
    "FACTUAL_WIKI":   {"semantic": 0.3, "keyword": 0.7},   # exact names matter most
    "NARRATIVE_BOOK": {"semantic": 0.7, "keyword": 0.3},   # meaning over exact words
    "THEMATIC":       {"semantic": 0.65, "keyword": 0.35},
    "GENERAL":        {"semantic": 0.5,  "keyword": 0.5},
}

# ──────────────────────────────────────────────
# Primary rule-based classifier
# ──────────────────────────────────────────────

def classify_intent_rules(query: str) -> Intent | None:
    """
    Fast regex-based classification.
    Returns None if the query is ambiguous (triggers LLM fallback).
    """
    q = query.strip()

    if _QUOTE_PATTERNS.search(q):
        return "QUOTE_REQUEST"

    thematic = bool(_THEMATIC_PATTERNS.search(q))
    narrative = bool(_NARRATIVE_PATTERNS.search(q))
    factual = bool(_FACTUAL_PATTERNS.search(q))

    if thematic and not narrative and not factual:
        return "THEMATIC"
    if narrative and not thematic:
        return "NARRATIVE_BOOK"
    if factual and not narrative and not thematic:
        return "FACTUAL_WIKI"

    # Multiple signals or no clear match → ambiguous
    return None


# ──────────────────────────────────────────────
# LLM fallback classifier (Groq)
# ──────────────────────────────────────────────

_CLASSIFICATION_SYSTEM_PROMPT = """
You are a query intent classifier for a Dune universe chatbot.
Classify the user's query into EXACTLY ONE of these intents:

- QUOTE_REQUEST: User wants a quote or specific words said by a character.
- FACTUAL_WIKI: User wants facts, definitions, or lore about people/places/things.
- NARRATIVE_BOOK: User asks about plot events, scenes, or story sequences.
- THEMATIC: User asks about themes, symbolism, or deeper meaning.
- GENERAL: None of the above.

Respond with ONLY a JSON object like: {"intent": "FACTUAL_WIKI"}
No explanation. No other text.
""".strip()


async def classify_intent_llm(query: str, groq_client) -> Intent:
    """
    LLM-based fallback classification using Groq.
    Called only when rule-based classifier returns None.
    """
    import json

    try:
        response = await groq_client.chat.completions.acreate(
            model="llama-3.1-8b-instant",   # Use fast small model for classification
            messages=[
                {"role": "system", "content": _CLASSIFICATION_SYSTEM_PROMPT},
                {"role": "user", "content": f"Query: {query}"},
            ],
            max_tokens=20,
            temperature=0.0,
        )
        content = response.choices[0].message.content.strip()
        data = json.loads(content)
        intent = data.get("intent", "GENERAL")
        if intent not in INTENT_WEIGHTS:
            intent = "GENERAL"
        return intent
    except Exception as e:
        logger.warning(f"LLM intent classification failed: {e}. Falling back to GENERAL.")
        return "GENERAL"


# ──────────────────────────────────────────────
# Public interface
# ──────────────────────────────────────────────

async def classify_intent(query: str, groq_client=None) -> Intent:
    """
    Classify user query intent. Rule-based first; LLM fallback if ambiguous.

    Args:
        query: The raw user message.
        groq_client: An async Groq client instance (required for LLM fallback).

    Returns:
        One of: QUOTE_REQUEST | FACTUAL_WIKI | NARRATIVE_BOOK | THEMATIC | GENERAL
    """
    intent = classify_intent_rules(query)
    if intent is not None:
        logger.debug(f"Intent (rules): {intent!r} for query: {query[:60]!r}")
        return intent

    if groq_client is not None:
        intent = await classify_intent_llm(query, groq_client)
        logger.debug(f"Intent (LLM): {intent!r} for query: {query[:60]!r}")
        return intent

    logger.debug("No groq_client provided for fallback; defaulting to GENERAL.")
    return "GENERAL"
