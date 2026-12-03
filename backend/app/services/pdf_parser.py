import hashlib
import io
import logging
import pymupdf as fitz  # PyMuPDF
from typing import Tuple, List

logger = logging.getLogger(__name__)


class PDFParseException(Exception):
    """Raised when PDF extraction fails or content is unreadable."""
    pass


class PDFParserService:
    """Extracts text page by page from uploaded PDF files using PyMuPDF."""

    @staticmethod
    def compute_sha256(file_bytes: bytes) -> str:
        """Calculate SHA-256 hash of raw file bytes for deduplication."""
        return hashlib.sha256(file_bytes).hexdigest()

    @classmethod
    def extract_text_pages(cls, file_bytes: bytes, filename: str) -> Tuple[str, List[Tuple[int, str]]]:
        """
        Parses PDF bytes, validates readability, and extracts text page by page.
        
        Args:
            file_bytes: Raw binary content of the PDF.
            filename: Original name of the uploaded document.
            
        Returns:
            Tuple of (doc_id, [(page_number, extracted_text), ...]) where page_number is 1-indexed.
            
        Raises:
            PDFParseException: If PDF is corrupt, password-protected, empty, or scanned without OCR text.
        """
        if not file_bytes:
            raise PDFParseException("The uploaded file is empty (0 bytes).")

        file_hash = cls.compute_sha256(file_bytes)
        doc_id = file_hash[:16]  # Deterministic 16-character identifier

        try:
            doc = fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf")
        except Exception as e:
            logger.error(f"Failed to open PDF stream for {filename}: {str(e)}")
            raise PDFParseException(f"Unable to read PDF file '{filename}'. The file may be corrupted.")

        try:
            if doc.is_encrypted:
                raise PDFParseException(f"File '{filename}' is password-protected or encrypted. Please provide an unencrypted PDF.")

            page_count = len(doc)
            if page_count == 0:
                raise PDFParseException(f"PDF '{filename}' contains 0 pages.")

            extracted_pages: List[Tuple[int, str]] = []
            total_chars = 0

            for page_index in range(page_count):
                page = doc.load_page(page_index)
                page_text = page.get_text("text") or ""
                # Clean up excess whitespace and null bytes
                cleaned_text = " ".join(page_text.replace("\x00", "").split())
                
                if cleaned_text:
                    total_chars += len(cleaned_text)
                    extracted_pages.append((page_index + 1, cleaned_text))

            # Quality validation: Check if PDF has extractable text
            if total_chars < 25 or len(extracted_pages) == 0:
                raise PDFParseException(
                    f"PDF '{filename}' has no extractable text. Scanned or image-only documents without an OCR layer cannot be indexed."
                )

            logger.info(f"Successfully extracted {len(extracted_pages)}/{page_count} pages with text ({total_chars} chars) from '{filename}'")
            return doc_id, extracted_pages

        finally:
            doc.close()
