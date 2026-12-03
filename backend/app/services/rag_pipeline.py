import time
import logging
from typing import Optional, List
from app.config import settings
from app.schemas.chat import ChatQueryRequest, ChatQueryResponse, Citation
from app.schemas.document import DocumentChunk
from app.services.embedding_service import embedding_service
from app.services.vector_store import vector_store
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class RAGPipelineService:
    """
    High-level orchestrator for Document Question-Answering.
    Connects query embedding, vector similarity search, threshold filtering,
    prompt assembly, and LLM answer generation.
    """

    @staticmethod
    def _is_overview_query(query: str) -> bool:
        """Detects broad summary or overview prompts that have low direct keyword similarity."""
        q_lower = query.lower().strip()
        overview_markers = (
            "summarize",
            "summary",
            "overview",
            "what is this about",
            "what is it about",
            "about this document",
            "about this pdf",
            "describe this",
            "key points",
            "main points",
            "tell me about",
        )
        return any(marker in q_lower for marker in overview_markers)

    @staticmethod
    def answer_query(request: ChatQueryRequest) -> ChatQueryResponse:
        """
        Executes end-to-end RAG pipeline for a given query.
        """
        start_time = time.perf_counter()
        query = request.query.strip()
        top_k = request.top_k or settings.TOP_K_CHUNKS
        threshold = request.similarity_threshold if request.similarity_threshold is not None else settings.SIMILARITY_THRESHOLD

        # Broad summary/overview prompts often have low cosine similarity to specific body text;
        # relax the cutoff unless the caller explicitly requested a strict high threshold.
        effective_threshold = 0.0 if (RAGPipelineService._is_overview_query(query) and threshold < 0.80) else threshold

        logger.info(
            f"Processing query: '{query}' (doc_id={request.doc_id}, top_k={top_k}, "
            f"threshold={threshold}, effective_threshold={effective_threshold})"
        )

        # 1. Generate Query Vector Embedding
        embed_start = time.perf_counter()
        query_embedding = embedding_service.embed_text(query)
        embed_latency = (time.perf_counter() - embed_start) * 1000

        # 2. Retrieve Top-K Semantically Similar Chunks from ChromaDB
        search_start = time.perf_counter()
        retrieved_chunks: List[DocumentChunk] = vector_store.query_similar_chunks(
            query_embedding=query_embedding,
            top_k=top_k,
            doc_id=request.doc_id,
            similarity_threshold=effective_threshold,
        )
        search_latency = (time.perf_counter() - search_start) * 1000

        # 3. Build Citation Metadata for Source Attribution
        citations: List[Citation] = []
        for chunk in retrieved_chunks:
            citations.append(
                Citation(
                    chunk_id=chunk.chunk_id,
                    doc_id=chunk.doc_id,
                    document_name=chunk.document_name,
                    page_number=chunk.page_number,
                    snippet=chunk.content[:280] + ("..." if len(chunk.content) > 280 else ""),
                    similarity_score=chunk.score or 0.0,
                )
            )

        # 4. Generate Answer via LLM
        llm_start = time.perf_counter()
        answer, sufficient_evidence, model_used = llm_service.generate_answer(
            query=query,
            chunks=retrieved_chunks,
        )
        llm_latency = (time.perf_counter() - llm_start) * 1000

        total_latency = (time.perf_counter() - start_time) * 1000

        logger.info(
            f"Query completed in {total_latency:.1f}ms (Embed: {embed_latency:.1f}ms, "
            f"Search: {search_latency:.1f}ms, LLM: {llm_latency:.1f}ms) with {len(citations)} citations."
        )

        return ChatQueryResponse(
            query=query,
            answer=answer,
            citations=citations,
            sufficient_evidence=sufficient_evidence,
            latency_ms=round(total_latency, 2),
            model_used=model_used,
        )


rag_pipeline = RAGPipelineService()
