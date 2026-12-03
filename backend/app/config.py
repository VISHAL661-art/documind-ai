import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings loaded from environment or .env file."""
    
    # App info
    APP_NAME: str = "DocuMind AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Storage paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    UPLOAD_DIR: Path = DATA_DIR / "uploads"
    CHROMA_PERSIST_DIR: Path = DATA_DIR / "chroma_db"
    
    # File limits
    MAX_FILE_SIZE_MB: int = 15  # Max PDF size in Megabytes
    ALLOWED_CONTENT_TYPES: list[str] = ["application/pdf"]
    
    # RAG & Chunking settings
    DEFAULT_CHUNK_SIZE: int = 600       # Target characters per chunk (~100-150 words)
    DEFAULT_CHUNK_OVERLAP: int = 100    # Character overlap between adjacent chunks
    TOP_K_CHUNKS: int = 4               # Number of context chunks retrieved
    SIMILARITY_THRESHOLD: float = 0.35  # Cosine similarity score cutoff (0 to 1)
    
    # Embeddings
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # LLM Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    FALLBACK_MODEL: str = "gemini-flash-lite-latest"
    
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

# Ensure critical directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
