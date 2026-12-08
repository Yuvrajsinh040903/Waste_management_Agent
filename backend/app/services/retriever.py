from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
from backend.app.services.embeddings import get_embedding_manager
from backend.app.services.vectorstore import get_vector_store


class RAGRetriever:
    def __init__(self):
        self.emb = get_embedding_manager()
        self.vs = get_vector_store()

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        query_emb = self.emb.generate([query])[0]
        results = self.vs.query_by_embedding(query_emb, n_results=top_k)

        retrieved: List[Dict[str, Any]] = []
        if results.get("documents") and results["documents"][0]:
            documents = results["documents"][0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            ids = results.get("ids", [[]])[0]

            for i, (doc_id, doc, meta, dist) in enumerate(zip(ids, documents, metadatas, distances)):
                retrieved.append(
                    {
                        "id": doc_id,
                        "content": doc,
                        "metadata": meta,
                        "similarity_score": 1 - dist,
                        "distance": dist,
                        "rank": i + 1,
                    }
                )
        return retrieved


_RETRIEVER: RAGRetriever | None = None


def get_retriever() -> RAGRetriever:
    global _RETRIEVER
    if _RETRIEVER is None:
        _RETRIEVER = RAGRetriever()
    return _RETRIEVER


