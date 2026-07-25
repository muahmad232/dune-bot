"""
Global application state container.
Used to hold loaded models and singletons, preventing circular imports.
"""

class AppState:
    embedder = None
    reranker = None
    supabase_client = None

app_state = AppState()
