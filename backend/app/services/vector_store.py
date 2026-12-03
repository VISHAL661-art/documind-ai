import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import settings
from app.schemas.document import DocumentChunk, DocumentMetadata

logger = logging.getLogger(__name__)


class VectorStoreService:
    """
    Manages vector storage and similarity retrieval using persistent ChromaDB.
    Maintains a document registry JSON file alongside vector collections.
    """
    COLLECTION_NAME = "documind_chunks"

    def __init__(self):
        self.persist_dir = settings.CHROMA_PERSIST_DIR
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        self.registry_file = self.persist_dir / "documents_registry.json"
        self._init_client()

    def _init_client(self):
        """Initializes ChromaDB persistent client and cosine similarity collection."""
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"ChromaDB persistent collection '{self.COLLECTION_NAME}' initialized at {self.persist_dir}")

    # ================= Document Registry =================

    def _read_registry(self) -> Dict[str, Dict[str, Any]]:
        """Reads metadata registry from disk."""
        if not self.registry_file.exists():
            return {}
        try:
            with open(self.registry_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to read registry: {e}. Reinitializing.")
            return {}

    def _save_registry(self, registry: Dict[str, Dict[str, Any]]):
        """Persists metadata registry to disk."""
        with open(self.registry_file, "w", encoding="utf-8") as f:
            json.dump(registry, f, indent=2, default=str)

    def is_document_indexed(self, doc_id: str) -> bool:
        """Checks if a document ID is already registered and indexed."""
        registry = self._read_registry()
        return doc_id in registry

    def list_documents(self) -> List[DocumentMetadata]:
        """Lists all indexed documents with metadata."""
        registry = self._read_registry()
        docs = []
        for doc_data in registry.values():
            try:
                docs.append(DocumentMetadata(**doc_data))
            except Exception as e:
                logger.error(f"Error parsing registry doc: {e}")
        # Sort by creation date descending
        docs.sort(key=lambda d: d.created_at, reverse=True)
        return docs

    def get_document(self, doc_id: str) -> Optional[DocumentMetadata]:
        """Retrieves metadata for a specific document."""
        registry = self._read_registry()
        doc_data = registry.get(doc_id)
        if doc_data:
            return DocumentMetadata(**doc_data)
        return None

    # ================= Chunk Operations =================

    def add_document(
        self,
        metadata: DocumentMetadata,
        chunks: List[DocumentChunk],
        embeddings: List[List[float]],
    ):
        """
        Stores document chunks and vector embeddings into ChromaDB and updates registry.
        """
        if not chunks:
            return

        ids = [chunk.chunk_id for chunk in chunks]
        documents = [chunk.content for chunk in chunks]
        metadatas = [
            {
                "doc_id": chunk.doc_id,
                "document_name": chunk.document_name,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
            }
            for chunk in chunks
        ]

        # Upsert into ChromaDB
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

        # Update registry
        registry = self._read_registry()
        registry[metadata.doc_id] = metadata.model_dump()
        self._save_registry(registry)
        logger.info(f"Successfully stored {len(chunks)} vectors for doc {metadata.doc_id} ('{metadata.filename}')")

    def delete_document(self, doc_id: str) -> bool:
        """
        Removes all vectors belonging to doc_id and deletes it from the registry.
        """
        registry = self._read_registry()
        if doc_id not in registry:
            return False

        try:
            # Delete from ChromaDB
            self.collection.delete(where={"doc_id": doc_id})
        except Exception as e:
            logger.warning(f"Chroma delete for doc_id {doc_id}: {e}")

        # Remove from registry
        del registry[doc_id]
        self._save_registry(registry)
        logger.info(f"Deleted document {doc_id} and its associated vectors.")
        return True

    def query_similar_chunks(
        self,
        query_embedding: List[float],
        top_k: int = 4,
        doc_id: Optional[str] = None,
        similarity_threshold: float = 0.30,
    ) -> List[DocumentChunk]:
        """
        Retrieves top-k similar chunks using cosine similarity.
        
        Chroma cosine distance d in [0, 2], where cosine similarity = 1 - d.
        Only chunks with similarity >= similarity_threshold are returned.
        """
        where_filter = {"doc_id": doc_id} if doc_id else None

        # Check if collection is empty
        count = self.collection.count()
        if count == 0:
            return []

        actual_k = min(top_k, count)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=actual_k,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        retrieved_chunks: List[DocumentChunk] = []

        if not results or not results["ids"] or not results["ids"][0]:
            return []

        ids = results["ids"][0]
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, content, meta, dist in zip(ids, docs, metas, distances):
            # Chroma returns cosine distance
            # Cosine similarity = 1.0 - distance
            similarity = round(max(0.0, min(1.0, 1.0 - dist)), 4)
            
            if similarity >= similarity_threshold:
                retrieved_chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        doc_id=meta.get("doc_id", ""),
                        document_name=meta.get("document_name", "Unknown"),
                        page_number=meta.get("page_number", 1),
                        chunk_index=meta.get("chunk_index", 0),
                        content=content,
                        score=similarity,
                    )
                )

        logger.info(f"Retrieved {len(retrieved_chunks)} chunks above similarity threshold {similarity_threshold}")
        return retrieved_chunks


# Global singleton instance
vector_store = VectorStoreService()
