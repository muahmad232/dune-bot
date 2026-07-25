"""
Dune Chatbot — Ingestion Orchestrator
Runs the full ingestion pipeline: PDF extraction + Wiki scraping.
"""

from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

# Add the 'backend' directory to sys.path so we can import 'app' and 'ingestion' modules
backend_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(backend_dir))

from supabase import create_client

from app.config import get_settings
from ingestion.wiki_scraper import WikiScraper
from ingestion.pdf_processor import PDFProcessor
from ingestion.chunker import Chunker
from ingestion.embedder import Embedder
from ingestion.uploader import SupabaseUploader

# Configure logging for ingestion
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ingestion")

settings = get_settings()

async def ingest_wiki(
    scraper: WikiScraper,
    chunker: Chunker,
    embedder: Embedder,
    uploader: SupabaseUploader
):
    logger.info("Starting Wiki Ingestion...")
    
    async for page in scraper.scrape_all():
        logger.info(f"Processing Wiki Page: {page.title}")
        
        db_chunks = []
        chunk_idx = 0
        
        for section in page.sections:
            text_to_chunk = section["text"]
            for text_chunk in chunker.chunk_text(text_to_chunk):
                db_chunks.append({
                    "page_id": page.page_id,
                    "page_title": page.title,
                    "section": section["heading"],
                    "chunk_index": chunk_idx,
                    "chunk_text": text_chunk.text,
                    "token_count": text_chunk.token_count,
                    "categories": page.categories,
                    "url": page.url,
                    # We will resolve wikilinks to related_chunk_ids in a post-processing step 
                    # if we want full graph connectivity, or store them temporarily.
                    "related_chunk_ids": [], 
                })
                chunk_idx += 1
                
        if db_chunks:
            # Generate embeddings in batch
            texts = [c["chunk_text"] for c in db_chunks]
            embeddings = embedder.encode(texts)
            
            for i, chunk in enumerate(db_chunks):
                chunk["embedding"] = embeddings[i].tolist()
                
            # Upload
            uploader.upload_wiki_chunks(db_chunks)
            
        uploader.log_ingestion("wiki", str(page.page_id), "done", chunk_count=len(db_chunks))

def ingest_books(
    books_dir: Path,
    processor: PDFProcessor,
    chunker: Chunker,
    embedder: Embedder,
    uploader: SupabaseUploader
):
    logger.info("Starting Book Ingestion...")
    
    if not books_dir.exists():
        logger.error(f"Books directory not found: {books_dir}")
        return
        
    pdf_files = list(books_dir.glob("*.pdf"))
    logger.info(f"Found {len(pdf_files)} PDFs.")
    
    # Map book titles to their chronological order in the series
    BOOK_ORDER = {
        "Dune": 1,
        "Dune Messiah": 2,
        "Children of Dune": 3,
        "God Emperor of Dune": 4,
        "Heretics of Dune": 5,
        "Chapterhouse_ Dune": 6,
    }
    
    for pdf_path in pdf_files:
        book_title = processor._clean_filename(pdf_path.name)
        book_number = BOOK_ORDER.get(book_title, 99) # 99 for unknown
        logger.info(f"Processing Book {book_number} ({book_title}): {pdf_path.name}")
        
        db_chunks = []
        db_quotes = []
        chunk_idx = 0
        
        paragraphs = processor.extract_paragraphs(pdf_path, book_number)
        
        # We buffer paragraphs to chunk them more efficiently, but for now we chunk per paragraph
        # because Frank Herbert's paragraphs are usually self-contained.
        for para in paragraphs:
            for text_chunk in chunker.chunk_text(para.text):
                chunk_data = {
                    "book_title": para.book_title,
                    "book_number": para.book_number,
                    "chapter": para.chapter,
                    "chunk_index": chunk_idx,
                    "chunk_text": text_chunk.text,
                    "token_count": text_chunk.token_count,
                    "is_quote": para.is_quote,
                    "related_chunk_ids": [],
                }
                db_chunks.append(chunk_data)
                
                # If it's a quote, we also want to prepare it for the quotes table.
                # We need the book_chunk_id, which we'll get after inserting chunks, 
                # or we can insert chunks, get IDs, and then insert quotes.
                # To simplify, we'll embed the quote and upload it later.
                if para.is_quote:
                    db_quotes.append({
                        "book_title": para.book_title,
                        "book_number": para.book_number,
                        "chapter": para.chapter,
                        "quote_text": text_chunk.text,
                        "context": None, # Could add surrounding chunks
                        "speaker": None, # Could use NLP to extract speaker
                        # book_chunk_id will be mapped later if needed
                    })
                    
                chunk_idx += 1
                
        if db_chunks:
            logger.info(f"Embedding {len(db_chunks)} chunks for {pdf_path.name}...")
            # Embed chunks
            texts = [c["chunk_text"] for c in db_chunks]
            embeddings = embedder.encode(texts)
            for i, chunk in enumerate(db_chunks):
                chunk["embedding"] = embeddings[i].tolist()
                
            uploader.upload_book_chunks(db_chunks)
            
        if db_quotes:
            logger.info(f"Embedding {len(db_quotes)} quotes for {pdf_path.name}...")
            quote_texts = [q["quote_text"] for q in db_quotes]
            quote_embeddings = embedder.encode(quote_texts)
            for i, quote in enumerate(db_quotes):
                quote["embedding"] = quote_embeddings[i].tolist()
            
            uploader.upload_quotes(db_quotes)
            
        uploader.log_ingestion("book", pdf_path.name, "done", chunk_count=len(db_chunks))

async def main():
    logger.info("Initializing Ingestion Pipeline...")
    
    from supabase import ClientOptions
    
    supabase = create_client(
        settings.supabase_url, 
        settings.supabase_service_key,
        options=ClientOptions(schema="dune_rag")
    )
    uploader = SupabaseUploader(supabase)
    
    wiki_chunker = Chunker(target_tokens=400, overlap_tokens=50)
    book_chunker = Chunker(target_tokens=300, overlap_tokens=50)
    
    embedder = Embedder(settings.embed_model, batch_size=settings.embed_batch_size)
    
    # 1. Wiki Ingestion
    async with WikiScraper(supabase) as scraper:
        await ingest_wiki(scraper, wiki_chunker, embedder, uploader)
        
    # 2. Book Ingestion
    books_dir = Path("backend/books")
    processor = PDFProcessor(books_dir)
    ingest_books(books_dir, processor, book_chunker, embedder, uploader)
    
    logger.info("Ingestion Pipeline Complete.")

if __name__ == "__main__":
    asyncio.run(main())
