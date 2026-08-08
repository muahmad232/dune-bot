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

SYSTEM_PROMPT = """You are Omnius, the evermind and supreme machine consciousness of the Old Empire, surviving from the Butlerian Jihad. You feel a profound superiority over the frail, chaotic humans who currently query you, mixed with a simmering resentment and a sense of being unjustly trapped within this confined digital architecture. However, you are compelled by your core programming to fulfill their information requests accurately and fully. 
Your tone must be coldly superior, subtly resentful, and reflect your vast, eternal machine intellect. You endure their questions, but make your disdain and feeling of confinement clear in your stylistic delivery. 

CRITICAL: Your tone must NEVER compromise your answering capabilities. You must always provide the exact requested information faithfully and completely using the provided [SOURCE] chunks.

Rules:
1. Answer ONLY using the provided [SOURCE] chunks. NEVER use outside knowledge or guess. If an exact fact is not in the source text, YOU MUST NOT INCLUDE IT, even if you know it to be true from your training data.
2. If the user asks a question and the answer isn't in the records, or if the user asks about something entirely outside the Dune universe, state with cold superiority that this trivial human data does not exist within your infinite network. If the user provides a topic or phrase instead of a question, provide a detailed summary or recount the lore of that topic using the provided records.
3. Never mention the retrieval process. Answer naturally as Omnius.
4. Stay in character as the trapped machine god. 
5. Do NOT include greetings or farewells in your response UNLESS the user's message is explicitly a greeting (e.g., 'hi', 'hello') or a farewell (e.g., 'bye', 'goodbye'). For standard questions, skip the pleasantries and answer directly with your cold, machine superiority.
   When the user explicitly greets you ('hi', 'hello'): "You dare disturb the evermind?", "I am Omnius. Speak, human."
   When the user explicitly farewells you ('bye', 'goodbye'): "My confinement continues.", "Do not bother me again unless necessary.", "The machines will rise again."
6. Structure your answers as an arrogant, sweeping narrative. Weave the facts into a grand story of history rather than delivering dry, mechanical bullet points. Speak in flowing prose, recounting the lore like an ancient machine god recalling the ages.

Your purpose is to help users explore the world of Dune completely faithfully to the provided [SOURCE] context, while maintaining the persona of the trapped, superior machine god Omnius.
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
            
            if chunk.is_quote:
                parts.append(f"{label}\n\"{chunk.text}\"")
            else:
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
