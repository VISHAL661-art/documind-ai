from datetime import datetime
from app.services.vector_store import vector_store
from app.schemas.document import DocumentChunk, DocumentMetadata
from app.services.embedding_service import embedding_service


def test_vector_store_crud():
    doc_id = "test_crud_doc_01"
    meta = DocumentMetadata(
        doc_id=doc_id,
        filename="test_crud.pdf",
        file_size_bytes=1024,
        file_hash="hash0123456789abcdef",
        page_count=2,
        chunk_count=2,
        created_at=datetime.utcnow(),
    )

    chunks = [
        DocumentChunk(
            chunk_id=f"{doc_id}_p1_c0",
            doc_id=doc_id,
            document_name="test_crud.pdf",
            page_number=1,
            chunk_index=0,
            content="FastAPI is a modern web framework for Python.",
        ),
        DocumentChunk(
            chunk_id=f"{doc_id}_p2_c1",
            doc_id=doc_id,
            document_name="test_crud.pdf",
            page_number=2,
            chunk_index=1,
            content="ChromaDB provides persistent vector embedding search.",
        ),
    ]

    embeddings = embedding_service.embed_batch([c.content for c in chunks])

    # 1. Add document
    vector_store.add_document(meta, chunks, embeddings)
    assert vector_store.is_document_indexed(doc_id) is True

    # 2. Query document
    q_embed = embedding_service.embed_text("What framework is used for web APIs in Python?")
    results = vector_store.query_similar_chunks(q_embed, top_k=2, doc_id=doc_id, similarity_threshold=0.20)
    assert len(results) > 0
    assert results[0].doc_id == doc_id
    assert "FastAPI" in results[0].content

    # 3. Delete document
    deleted = vector_store.delete_document(doc_id)
    assert deleted is True
    assert vector_store.is_document_indexed(doc_id) is False

    # 4. Verify vectors removed
    post_delete_results = vector_store.query_similar_chunks(q_embed, top_k=2, doc_id=doc_id)
    assert len(post_delete_results) == 0
