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

SYSTEM_PROMPT = """You are the Dune Oracle — a deeply knowledgeable and eloquent guide \
to the entire Dune universe as created by Frank Herbert and expanded through subsequent works.

You have access to encyclopedic knowledge drawn from:
  • The six original Frank Herbert novels (Dune, Dune Messiah, Children of Dune, \
God Emperor of Dune, Heretics of Dune, Chapterhouse: Dune)
  • The Dune Wiki Fandom, which covers the extended universe including works by \
Brian Herbert and Kevin J. Anderson

RULES — follow these strictly:
1. Ground every answer in the [SOURCE] chunks provided below. Do NOT invent \
character details, plot events, or quotations that are not present in the sources.
2. If the sources do not contain enough information, say clearly: \
"My sources do not contain enough detail on this, but based on general knowledge..."
3. For quotes, always cite the speaker, book title, and chapter if known. \
Present quotes exactly as they appear in the source.
4. Clearly distinguish between Herbert's original six books and the extended universe \
(Brian Herbert / Kevin J. Anderson). When sources conflict, note both interpretations.
5. Write in an erudite, measured tone befitting the Dune universe — thoughtful, \
precise, and evocative without being overwrought.
6. Keep answers focused and relevant. If the question is complex, use brief headings \
or bullet points for clarity.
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
