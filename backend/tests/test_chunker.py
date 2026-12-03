import pytest
from app.services.chunker import TextChunkerService


def test_chunker_basic():
    pages = [
        (1, "Page one text content. " * 15),
        (2, "Page two text content with important facts. " * 10),
    ]
    chunks = TextChunkerService.chunk_document(
        doc_id="testdoc123",
        document_name="test.pdf",
        pages=pages,
        chunk_size=200,
        chunk_overlap=40,
    )

    assert len(chunks) > 0
    # Verify metadata preservation
    for chunk in chunks:
        assert chunk.doc_id == "testdoc123"
        assert chunk.document_name == "test.pdf"
        assert chunk.page_number in [1, 2]
        assert chunk.chunk_id.startswith("testdoc123_p")
        assert len(chunk.content) > 0


def test_chunker_invalid_overlap():
    pages = [(1, "Some text")]
    with pytest.raises(ValueError):
        TextChunkerService.chunk_document(
            doc_id="testdoc",
            document_name="test.pdf",
            pages=pages,
            chunk_size=100,
            chunk_overlap=150,  # overlap > chunk_size
        )
