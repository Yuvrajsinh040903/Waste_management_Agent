import os
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "RAG Chat Backend"
    environment: str = os.getenv("ENV", "development")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))

    groq_api_key: str | None = os.getenv("GROQ_API_KEY")
    embedding_model_name: str = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")

    chroma_persist_dir: str = os.path.abspath(
        os.getenv("CHROMA_PERSIST_DIR", "data/vector_store")
    )
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "pdf_documents")

    # PDF processing
    allowed_upload_types: tuple[str, ...] = (".pdf",)
    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "25"))

    # Text splitter
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))

    cors_origins: list[str] = (
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
        .split(",")
        if os.getenv("CORS_ORIGINS")
        else ["http://localhost:5173", "http://localhost:3000"]
    )


settings = Settings()


