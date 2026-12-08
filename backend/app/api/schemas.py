from __future__ import annotations

from typing import List, Any, Dict
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(5, ge=1, le=20)


class SourceDoc(BaseModel):
    id: str
    content: str
    metadata: Dict[str, Any]
    similarity_score: float
    distance: float
    rank: int


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc]


class IngestPathRequest(BaseModel):
    path: str


class IngestResponse(BaseModel):
    chunks: int
    added: int
    total_in_collection: int


