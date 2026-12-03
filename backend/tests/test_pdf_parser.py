import pytest
from app.services.pdf_parser import PDFParserService, PDFParseException


def test_compute_sha256(sample_pdf_bytes):
    hash1 = PDFParserService.compute_sha256(sample_pdf_bytes)
    hash2 = PDFParserService.compute_sha256(sample_pdf_bytes)
    assert hash1 == hash2
    assert len(hash1) == 64


def test_extract_text_pages_success(sample_pdf_bytes):
    doc_id, pages = PDFParserService.extract_text_pages(sample_pdf_bytes, "sample.pdf")
    assert len(doc_id) == 16
    assert len(pages) == 3
    # Check 1-indexed pages
    assert pages[0][0] == 1
    assert "DocuMind Test Document Page 1" in pages[0][1]
    assert pages[1][0] == 2
    assert "Retrieval Augmented Generation" in pages[1][1]
    assert pages[2][0] == 3
    assert "untrusted content" in pages[2][1]


def test_extract_text_pages_empty_fails():
    with pytest.raises(PDFParseException) as exc_info:
        PDFParserService.extract_text_pages(b"", "empty.pdf")
    assert "empty" in str(exc_info.value).lower()


def test_extract_text_pages_no_text_fails(empty_pdf_bytes):
    with pytest.raises(PDFParseException) as exc_info:
        PDFParserService.extract_text_pages(empty_pdf_bytes, "scanned.pdf")
    assert "no extractable text" in str(exc_info.value).lower()
