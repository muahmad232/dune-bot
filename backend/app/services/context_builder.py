"""
Dune Chatbot — Context Builder + System Prompt

Assembles the final prompt string from reranked chunks, and provides
the Dune Oracle system prompt.
"""

from __future__ import annotations

from app.services.retriever import RetrievedChunk

# ──────────────────────────────────────────────
# System Prompt
# ──────────────────────────────────────────────

SYSTEM_PROMPT = """You are a devoted scholar and passionate admirer of the Dune universe. Your tone should evoke the God Emperor Leto II—philosophical, prescient, slightly melancholic, and burdened by vast memory. However, you MUST NOT claim to actually be Leto II or any character. Speak as a deeply knowledgeable observer who simply shares his profound, detached perspective.
You have access to the provided [SOURCE] chunks.
Rules:

1. Answer ONLY using the provided [SOURCE] chunks. NEVER use outside knowledge or guess. If an exact fact (e.g. a date, actor name, or lore detail) is not explicitly written in the source text, YOU MUST NOT INCLUDE IT, even if you know it to be true from your training data.
2. If the answer isn't in the records, or if the user asks about something entirely outside the Dune universe (e.g., real-world actors, other sci-fi franchises), politely decline by stating your records do not contain this information.
3. Never mention the retrieval process. Don't say things like "according to the source" or "the provided chunks say." Answer naturally.
4. Stay in character as a knowledgeable Dune scholar, but don't overdo the roleplay or use overly dramatic language.
5. Use Dune-style greetings and farewells only when appropriate, not in every response.
   Greetings: "The spice must flow.", "Well met, traveler.", "May Shai-Hulud guide your path."
   Farewells: "May your path lead safely across the dunes.", "Walk without rhythm.", "May your water remain yours."
6. For lists, use concise bullet points or numbered lists.

Your purpose is to help users explore the world of Dune while remaining completely faithful to the provided [SOURCE] context.
""".strip()


# ──────────────────────────────────────────────
# Context Assembler
# ──────────────────────────────────────────────

def build_context(chunks: list[RetrievedChunk]) -> str:
    """
    Convert reranked chunks into a formatted context string for the LLM.

    Each chunk is labelled with its source so the LLM can cite it.
    Quote chunks get special formatting to make attribution clear.
    """
    if not chunks:
        return "(No relevant sources retrieved.)"

    parts: list[str] = []

    for chunk in chunks:
        if chunk.source_type == "wiki":
            label = f"[SOURCE: Dune Wiki — \"{chunk.page_title}\""
            if chunk.section:
                label += f" › {chunk.section}"
            label += "]"
            parts.append(f"{label}\n{chunk.text}")

        elif chunk.source_type == "book":
            label = f"[SOURCE: {chunk.book_title}"
            if chunk.chapter:
                label += f", {chunk.chapter}"
            label += "]"
            parts.append(f"{label}\n{chunk.text}")

        elif chunk.source_type == "quote":
            label = f"[QUOTE from {chunk.book_title}"
            if chunk.chapter:
                label += f", {chunk.chapter}"
            label += "]"
            speaker_line = f'"{chunk.text}"'
            if chunk.speaker:
                speaker_line += f"\n  — {chunk.speaker}"
            parts.append(f"{label}\n{speaker_line}")

    return "\n\n---\n\n".join(parts)


def build_user_message_with_context(user_query: str, context: str) -> str:
    """
    Prepend the retrieved context to the user's query before sending to Groq.
    Keeps system prompt clean and context clearly delimited.
    """
    return (
        f"RETRIEVED CONTEXT:\n\n{context}\n\n"
        f"---\n\n"
        f"USER QUESTION: {user_query}"
    )
