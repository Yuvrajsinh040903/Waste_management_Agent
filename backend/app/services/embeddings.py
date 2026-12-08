from __future__ import annotations

from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
from backend.app.core.config import settings


class EmbeddingManager:
    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.embedding_model_name
        self.model: SentenceTransformer | None = None
        self._load_model()

    def _load_model(self) -> None:
        self.model = SentenceTransformer(self.model_name)

    def generate(self, texts: List[str]) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("Embedding model not loaded")
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return np.asarray(embeddings)


# Singleton-ish accessor
_EMBEDDINGS: EmbeddingManager | None = None


def get_embedding_manager() -> EmbeddingManager:
    global _EMBEDDINGS
    if _EMBEDDINGS is None:
        _EMBEDDINGS = EmbeddingManager()
    return _EMBEDDINGS


