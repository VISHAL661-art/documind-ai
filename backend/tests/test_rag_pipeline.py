from app.schemas.chat import ChatQueryRequest
from app.services.rag_pipeline import rag_pipeline
from app.services.vector_store import vector_store
from app.schemas.document import DocumentChunk, DocumentMetadata
from app.services.embedding_service import embedding_service
from datetime import datetime


def test_rag_pipeline_with_grounded_answer():
    doc_id = "test_rag_pipeline_doc"
    meta = DocumentMetadata(
        doc_id=doc_id,
        filename="rag_test.pdf",
        file_size_bytes=2048,
        file_hash="ragpipelinehash0123",
        page_count=1,
        chunk_count=1,
        created_at=datetime.utcnow(),
    )

    chunks = [
        DocumentChunk(
            chunk_id=f"{doc_id}_p1_c0",
            doc_id=doc_id,
            document_name="rag_test.pdf",
            page_number=1,
            chunk_index=0,
            content="Project Apollo successfully landed the first humans on the Moon in July 1969.",
        )
    ]

    embeddings = embedding_service.embed_batch([c.content for c in chunks])
    vector_store.add_document(meta, chunks, embeddings)

    try:
        req = ChatQueryRequest(
            query="When did Apollo land humans on the Moon?",
            doc_id=doc_id,
            top_k=2,
            similarity_threshold=0.25,
        )

        response = rag_pipeline.answer_query(req)
        assert response.sufficient_evidence is True
        assert len(response.citations) > 0
        assert response.citations[0].page_number == 1
        assert response.citations[0].document_name == "rag_test.pdf"
        assert response.latency_ms > 0
        assert "1969" in response.answer or "Apollo" in response.answer
    finally:
        vector_store.delete_document(doc_id)


def test_rag_pipeline_overview_query():
    doc_id = "test_rag_overview_doc"
    meta = DocumentMetadata(
        doc_id=doc_id,
        filename="resume_sample.pdf",
        file_size_bytes=1024,
        file_hash="overviewhash0123",
        page_count=1,
        chunk_count=1,
        created_at=datetime.utcnow(),
    )

    chunks = [
        DocumentChunk(
            chunk_id=f"{doc_id}_p1_c0",
            doc_id=doc_id,
            document_name="resume_sample.pdf",
            page_number=1,
            chunk_index=0,
            content="Vishal Software Engineer experienced in Python, FastAPI, React, and Machine Learning.",
        )
    ]

    embeddings = embedding_service.embed_batch([c.content for c in chunks])
    vector_store.add_document(meta, chunks, embeddings)

    try:
        for query in ["summarize", "what is this about"]:
            req = ChatQueryRequest(
                query=query,
                doc_id=doc_id,
                top_k=4,
                similarity_threshold=0.30,
            )
            response = rag_pipeline.answer_query(req)
            assert response.sufficient_evidence is True
            assert len(response.citations) == 1
            assert "Vishal" in response.answer
    finally:
        vector_store.delete_document(doc_id)


def test_rag_pipeline_insufficient_evidence_refusal():
    # Query something completely absent
    req = ChatQueryRequest(
        query="What is the stock price of imaginary company XYZ987654321?",
        top_k=2,
        similarity_threshold=0.85,  # Very high threshold that forces no chunks
    )
    response = rag_pipeline.answer_query(req)
    assert response.sufficient_evidence is False
    assert "sufficient evidence" in response.answer.lower()
