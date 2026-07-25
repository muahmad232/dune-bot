"""
Dune Chatbot — Embedder
Wraps SentenceTransformer for batch encoding text chunks into vectors.
"""

from __future__ import annotations

import logging
from typing import Sequence
import numpy as np

logger = logging.getLogger(__name__)

class Embedder:
    """
    Sentence transformer embedder for text chunks.
    Uses BAAI/bge-small-en-v1.5 by default.
    """
    
    def __init__(self, model_name: str, batch_size: int = 64):
        self.model_name = model_name
        self.batch_size = batch_size
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.model_name}")
            # Use ONNX backend for CPU acceleration if available
            try:
                self._model = SentenceTransformer(self.model_name, backend="onnx")
            except Exception as e:
                logger.warning(f"ONNX backend failed ({e}). Falling back to PyTorch.")
                self._model = SentenceTransformer(self.model_name)
        return self._model

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        """
        Embed a single string or a list of strings.
        For BGE-small-en-v1.5, documents don't need prefixes, only queries do.
        """
        if not texts:
            return np.array([])
            
        embeddings = self.model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embeddings
