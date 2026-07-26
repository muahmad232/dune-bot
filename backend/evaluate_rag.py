import asyncio
import json
import sys
from pathlib import Path

# Add backend to sys.path
backend_dir = Path(__file__).resolve().parent
sys.path.append(str(backend_dir))

from app.state import app_state
from app.config import get_settings
from supabase import create_client, ClientOptions

settings = get_settings()

# Initialize State (bypassing FastAPI lifespan)
app_state.supabase_client = create_client(
    settings.supabase_url, 
    settings.supabase_service_key, 
    options=ClientOptions(schema='dune_rag')
)

from sentence_transformers import SentenceTransformer, CrossEncoder
app_state.embedder = SentenceTransformer(settings.embed_model, backend='onnx')
app_state.reranker = CrossEncoder(settings.reranker_model)

from app.services.retriever import Retriever
from app.services.llm_client import LLMClient
from app.services import intent_classifier, context_builder, reranker

async def run_evaluation():
    retriever = Retriever(app_state.supabase_client, app_state.embedder)
    llm_client = LLMClient()
    
    questions = [
        # Simple Facts
        "What is the reading order for Frank Herbert's original Dune books?",
        "Who is Paul Atreides?",
        # Quote Retrieval
        "What is the Bene Gesserit litany against fear?",
        "Give me a profound quote from God Emperor Leto II.",
        # Complex Lore
        "Explain the purpose of the Golden Path.",
        # Ambiguous/Multi-hop
        "Tell me about Duncan Idaho's ghola history.",
        "Who was Paul Atreides' grandfather on his mother's side?",
        # Edge Cases (RAG often fails)
        "Which actor played Paul in the recent Dune movies?", # Out of domain / external knowledge
        "Summarize the events of Dune but do NOT mention the word 'spice'.", # Negative constraint
        "List all the distinct factions in the Dune universe." # Exhaustive list
    ]
    
    results = []
    
    for i, q in enumerate(questions):
        print(f"Processing Q{i+1}: {q}")
        try:
            # 1. Intent
            intent = await intent_classifier.classify_intent(q, llm_client.client)
            
            # 2. Retrieve
            chunks = await retriever.retrieve(q, intent)
            
            # 3. Rerank
            top_chunks = reranker.rerank(q, chunks, app_state.reranker, settings.retrieval_final_count)
            
            # 4. Context & LLM
            context = context_builder.build_context(top_chunks)
            user_msg = context_builder.build_user_message_with_context(q, context)
            
            messages = [
                {"role": "system", "content": context_builder.SYSTEM_PROMPT},
                {"role": "user", "content": user_msg}
            ]
            
            answer = await llm_client.complete(messages)
            
            results.append({
                "question": q,
                "intent_detected": intent,
                "chunks_retrieved_count": len(chunks),
                "chunks_used_count": len(top_chunks),
                "answer": answer,
                "context_sample": context[:500] + "..." if context else "No context"
            })
            
        except Exception as e:
            print(f"Error on Q{i+1}: {e}")
            results.append({
                "question": q,
                "error": str(e)
            })
            
    # Save to file
    out_file = Path("evaluation_results.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"Evaluation complete. Saved to {out_file.absolute()}")

if __name__ == "__main__":
    asyncio.run(run_evaluation())
