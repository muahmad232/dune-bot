"""
Dune Chatbot — PDF Processor
Extracts text from the 6 Frank Herbert Dune novels.

Strategy:
  1. Open PDF with pdfplumber.
  2. Extract text page by page.
  3. Detect chapter boundaries using regex (e.g., "CHAPTER", "BOOK").
  4. Yield structured data (paragraphs, chapters, pages).
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from dataclasses import dataclass
from typing import Iterator

import pdfplumber

logger = logging.getLogger(__name__)

# Heuristics for chapter detection. Frank Herbert uses different styles
# across the 6 books (e.g., "Book One", "Chapter 1", or sometimes just epigraphs).
_CHAPTER_PATTERN = re.compile(
    r"^(?:chapter\s+\d+|book\s+(?:one|two|three|four|five|[ivx]+)|[ivx]+\.?)",
    re.IGNORECASE,
)

@dataclass
class BookParagraph:
    book_title: str
    book_number: int
    chapter: str | None
    text: str
    is_quote: bool

class PDFProcessor:
    def __init__(self, books_dir: Path | str):
        self.books_dir = Path(books_dir)

    def extract_paragraphs(self, pdf_path: Path, book_number: int) -> Iterator[BookParagraph]:
        """
        Extract text from a PDF, identifying chapters and paragraphs.
        """
        logger.info(f"Processing PDF: {pdf_path.name}")
        book_title = self._clean_filename(pdf_path.name)
        
        current_chapter: str | None = None
        
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if not text:
                    continue
                
                # Split by double newline to get paragraphs roughly
                raw_paragraphs = re.split(r'\n\s*\n', text)
                
                for p in raw_paragraphs:
                    p = p.strip()
                    if not p:
                        continue
                    
                    # Clean up newlines within a paragraph
                    p = re.sub(r'(?<!\n)\n(?!\n)', ' ', p)
                    p = re.sub(r'\s+', ' ', p)
                    
                    if _CHAPTER_PATTERN.match(p) and len(p) < 100:
                        current_chapter = p
                        continue
                    
                    # Quote heuristic: starts with quote, contains em-dash, often italicized in source
                    # (pdfplumber text extraction loses formatting, so we rely on text patterns)
                    is_quote = self._detect_quote(p)
                    
                    yield BookParagraph(
                        book_title=book_title,
                        book_number=book_number,
                        chapter=current_chapter,
                        text=p,
                        is_quote=is_quote
                    )

    def _clean_filename(self, filename: str) -> str:
        """Extract a readable title from Anna's Archive filenames."""
        # e.g., "Dune - Dune 1 -- Frank Herbert -- ... -- Anna’s Archive.pdf"
        parts = filename.split('--')
        if parts:
            title = parts[0].split('-')[0].strip()
            return title
        return filename.replace('.pdf', '')
    
    def _detect_quote(self, text: str) -> bool:
        """
        Heuristic to detect if a paragraph is a quote/epigraph.
        Frank Herbert epigraphs often end with an attribution like "- Princess Irulan" or "—From the..."
        """
        if text.startswith('"') and text.endswith('"'):
            return True
        if "—" in text or "-" in text:
            # Check if the last part looks like a name attribution
            parts = re.split(r'[—\-]', text)
            if len(parts) > 1 and len(parts[-1].split()) <= 6:
                return True
        return False
