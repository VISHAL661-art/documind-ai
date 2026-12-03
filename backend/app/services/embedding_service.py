import logging
from typing import List, Optional
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Singleton embedding service using sentence-transformers (all-MiniLM-L6-v2).
    Generates 384-dimensional dense vector embeddings.
    """
    _instance: Optional["EmbeddingService"] = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        """Lazy model loader to accelerate API initialization."""
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL_NAME}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
            logger.info("Embedding model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load SentenceTransformer model: {str(e)}")
            raise RuntimeError(f"Embedding model initialization failed: {str(e)}")

    def embed_text(self, text: str) -> List[float]:
        """Embed a single text string into a normalized dense vector."""
        if not text or not text.strip():
            text = " "
        embedding = self._model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Embed a list of text passages efficiently in mini-batches."""
        if not texts:
            return []
        cleaned_texts = [t if (t and t.strip()) else " " for t in texts]
        embeddings = self._model.encode(
            cleaned_texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embeddings.tolist()


# Global instance
embedding_service = EmbeddingService()
