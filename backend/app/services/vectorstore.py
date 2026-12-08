from __future__ import annotations

import os
import uuid
from typing import Any, List, Dict

import chromadb
from backend.app.core.config import settings


class VectorStore:
    def __init__(self, collection_name: str | None = None, persist_directory: str | None = None):
        self.collection_name = collection_name or settings.chroma_collection
        self.persist_directory = persist_directory or settings.chroma_persist_dir

        os.makedirs(self.persist_directory, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "PDF document embeddings for RAG"},
        )

    def count(self) -> int:
        return self.collection.count()

    def add(self, documents: List[Any], embeddings) -> int:
        ids: List[str] = []
        metadatas: List[Dict[str, Any]] = []
        docs: List[str] = []
        embs: List[List[float]] = []

        for i, (doc, emb) in enumerate(zip(documents, embeddings)):
            did = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(did)
            metadata = dict(getattr(doc, "metadata", {}) or {})
            metadata["doc_index"] = i
            metadata["content_length"] = len(getattr(doc, "page_content", "") or "")
            metadatas.append(metadata)
            docs.append(getattr(doc, "page_content", ""))
            embs.append(list(map(float, emb)))

        self.collection.add(ids=ids, embeddings=embs, metadatas=metadatas, documents=docs)
        return len(ids)

    def query_by_embedding(self, embedding, n_results: int = 5) -> Dict[str, Any]:
        return self.collection.query(query_embeddings=[list(map(float, embedding))], n_results=n_results)


_VECTOR: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _VECTOR
    if _VECTOR is None:
        _VECTOR = VectorStore()
    return _VECTOR


