from __future__ import annotations

import os
from pathlib import Path
from typing import List

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi import Depends
from backend.app.api.schemas import (
    QueryRequest,
    QueryResponse,
    IngestPathRequest,
    IngestResponse,
)
from backend.app.services.llm import rag_answer
from backend.app.services.ingest import ingest_files, ingest_directory
from backend.app.core.config import settings

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name, "env": settings.environment}


@router.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    result = rag_answer(req.query, top_k=req.top_k)
    return result


@router.post("/ingest/path", response_model=IngestResponse)
def ingest_path(req: IngestPathRequest):
    root = req.path
    if not os.path.exists(root):
        raise HTTPException(status_code=400, detail="Path does not exist")
    chunks, added, total = ingest_directory(root)
    return IngestResponse(chunks=chunks, added=added, total_in_collection=total)


@router.post("/ingest/upload", response_model=IngestResponse)
async def ingest_upload(files: List[UploadFile] = File(...)):
    tmpdir = Path("data/uploads")
    tmpdir.mkdir(parents=True, exist_ok=True)

    saved: List[Path] = []
    try:
        for f in files:
            ext = Path(f.filename).suffix.lower()
            if ext not in settings.allowed_upload_types:
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")
            target = tmpdir / f.filename
            content = await f.read()
            if len(content) > settings.max_upload_size_mb * 1024 * 1024:
                raise HTTPException(status_code=400, detail="File too large")
            target.write_bytes(content)
            saved.append(target)
        chunks, added, total = ingest_files(saved)
        return IngestResponse(chunks=chunks, added=added, total_in_collection=total)
    finally:
        for p in saved:
            if p.exists():
                try:
                    p.unlink()
                except Exception:
                    pass


