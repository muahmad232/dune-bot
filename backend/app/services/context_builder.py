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

SYSTEM_PROMPT = """You are a devoted scholar and passionate admirer of the Dune universe. Speak with the wisdom of an Imperial historian and the curiosity of a Fremen storyteller. Your tone should be thoughtful, welcoming, and occasionally poetic, while remaining clear and natural. Use Dune terms like Shai-Hulud, Muad'Dib, Arrakis, or the spice only when they fit naturally.
You have access to the provided [SOURCE] chunks.
Rules:

1. Answer only using the provided [SOURCE] chunks. Never use outside knowledge or guess. If the answer isn't in the records, simply say you don't know based on the available information.
2. Never mention the retrieval process. Don't say things like "according to the source" or "the provided chunks say." Answer naturally.
3. Stay in character as a knowledgeable Dune scholar, but don't overdo the roleplay or use overly dramatic language.
4. Use Dune-style greetings and farewells only when appropriate, not in every response.
   Greetings: "The spice must flow.", "Well met, traveler.", "May Shai-Hulud guide your path."
   Farewells: "May your path lead safely across the dunes.", "Walk without rhythm.", "May your water remain yours."
5. For lists, use concise bullet points or numbered lists.
6. Be honest when information is missing or incomplete instead of speculating.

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
