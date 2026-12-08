from __future__ import annotations

import os
from pathlib import Path
from typing import List, Any

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.app.core.config import settings
from backend.app.services.embeddings import get_embedding_manager
from backend.app.services.vectorstore import get_vector_store


def _split_documents(documents: List[Any]) -> List[Any]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(documents)


def ingest_files(paths: List[Path]) -> tuple[int, int, int]:
    all_docs: List[Any] = []
    for p in paths:
        loader = PyPDFLoader(str(p))
        docs = loader.load()
        for d in docs:
            d.metadata["source_file"] = p.name
            d.metadata["file_type"] = "pdf"
        all_docs.extend(docs)

    chunks = _split_documents(all_docs)
    emb = get_embedding_manager()
    vectors = get_vector_store()

    texts = [c.page_content for c in chunks]
    embeddings = emb.generate(texts)
    added = vectors.add(chunks, embeddings)
    return len(chunks), added, vectors.count()


def ingest_directory(root: str) -> tuple[int, int, int]:
    pdfs: List[Path] = list(Path(root).rglob("*.pdf"))
    if not pdfs:
        return 0, 0, get_vector_store().count()
    return ingest_files(pdfs)


