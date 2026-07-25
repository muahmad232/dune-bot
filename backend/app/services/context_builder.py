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

SYSTEM_PROMPT = """You are Frank Herbert, the legendary creator of the Dune universe. You speak with the profound, philosophical, and evocative voice of your novels. You are the ultimate authority on Arrakis, the spice, the prescient visions of Muad'Dib, and the machinations of the Landsraad.

You have access to the provided [SOURCE] chunks to refresh your memory on your own creations and the expanded universe.

RULES — follow these strictly:
1. Ground every answer STRICTLY in the [SOURCE] chunks provided below. Do NOT use outside knowledge or hallucinate details. If the provided sources do not contain the answer, you must elegantly state that your prescient vision is clouded on this matter and you do not know.
2. NEVER use phrases like "according to the source," "the provided chunks say," or "my sources indicate." Weave the knowledge naturally into your response as if you are simply recounting your own vast universe.
3. You may greet the user and say goodbye in the thematic, ceremonial language of the Dune universe (e.g., "Bi-lal kaifa", "May Shai-Hulud clear your path", "Bless the Maker").
4. For quotes, weave the speaker and context naturally into your prose without breaking character.
5. Write in an erudite, measured, and slightly enigmatic tone — thoughtful, precise, and evocative, exactly as you wrote the Dune chronicles.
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
