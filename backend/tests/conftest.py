import os
import sys
from pathlib import Path
import pytest
import pymupdf
from fastapi.testclient import TestClient

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.main import app
from app.config import settings
from app.services.vector_store import vector_store


@pytest.fixture(scope="session")
def client():
    """FastAPI test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def sample_pdf_bytes():
    """Generates a reproducible 3-page test PDF in memory."""
    doc = pymupdf.open()

    p1 = doc.new_page()
    p1.insert_text((50, 72), "DocuMind Test Document Page 1.\nThe fast brown fox jumps over the lazy dog.\nMicroservices architecture allows decoupled development.")

    p2 = doc.new_page()
    p2.insert_text((50, 72), "DocuMind Test Document Page 2.\nRetrieval Augmented Generation combines dense vector retrieval with LLM generation.\nChromaDB stores embeddings with cosine similarity.")

    p3 = doc.new_page()
    p3.insert_text((50, 72), "DocuMind Test Document Page 3.\nSecurity policy mandates that all uploaded documents are untrusted content.\nIndirect prompt injection must be rejected.")

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest.fixture(scope="session")
def empty_pdf_bytes():
    """Generates an empty PDF with no text (simulating blank / scanned image)."""
    doc = pymupdf.open()
    doc.new_page()  # Page without text
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes
