"""
Dune Chatbot — Chunker
Splits text into context-aware chunks using spaCy for sentence boundary detection.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterator
import spacy

logger = logging.getLogger(__name__)

try:
    nlp = spacy.load("en_core_web_sm", disable=["ner", "tagger", "parser", "lemmatizer"])
    nlp.enable_pipe("senter")
except OSError:
    logger.warning("spacy en_core_web_sm model not found. Run: python -m spacy download en_core_web_sm")
    nlp = spacy.blank("en")
    nlp.add_pipe("sentencizer")

@dataclass
class TextChunk:
    text: str
    token_count: int

class Chunker:
    """
    Chunks text by sentences, trying to reach a target token size while preserving context.
    Approximates token count using character count (1 token ≈ 4 chars) to avoid 
    slow tiktoken overhead during bulk processing.
    """
    
    def __init__(self, target_tokens: int, overlap_tokens: int):
        self.target_chars = target_tokens * 4
        self.overlap_chars = overlap_tokens * 4

    def chunk_text(self, text: str) -> Iterator[TextChunk]:
        """
        Yields chunks of text, never splitting mid-sentence.
        """
        if not text.strip():
            return
            
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]
        
        current_chunk = ""
        
        for i, sentence in enumerate(sentences):
            if not current_chunk:
                current_chunk = sentence
            elif len(current_chunk) + len(sentence) + 1 <= self.target_chars:
                current_chunk += " " + sentence
            else:
                # Yield current chunk
                yield TextChunk(text=current_chunk, token_count=len(current_chunk) // 4)
                
                # Start new chunk with overlap
                # Backtrack to include overlap sentences
                overlap_text = ""
                back_idx = i - 1
                while back_idx >= 0 and len(overlap_text) + len(sentences[back_idx]) < self.overlap_chars:
                    overlap_text = sentences[back_idx] + " " + overlap_text
                    back_idx -= 1
                    
                current_chunk = (overlap_text + sentence).strip()
                
        if current_chunk:
            yield TextChunk(text=current_chunk, token_count=len(current_chunk) // 4)
