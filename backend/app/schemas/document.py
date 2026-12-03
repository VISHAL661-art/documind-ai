from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """Represents an extracted and chunked segment of text from a document."""
    chunk_id: str = Field(..., description="Unique chunk identifier: {doc_id}_p{page}_c{idx}")
    doc_id: str = Field(..., description="Unique document ID (hash-based)")
    document_name: str = Field(..., description="Original filename of the document")
    page_number: int = Field(..., description="1-indexed page number where the chunk originates")
    chunk_index: int = Field(..., description="Index of this chunk within the document")
    content: str = Field(..., description="Cleaned textual passage")
    score: Optional[float] = Field(None, description="Relevance / similarity score during retrieval")


class DocumentMetadata(BaseModel):
    """Metadata describing an indexed PDF document."""
    doc_id: str = Field(..., description="Deterministic or unique ID for the document")
    filename: str = Field(..., description="Name of the uploaded PDF file")
    file_size_bytes: int = Field(..., description="File size in bytes")
    file_hash: str = Field(..., description="SHA-256 hash of the file contents")
    page_count: int = Field(..., description="Total number of pages extracted")
    chunk_count: int = Field(..., description="Total number of chunks stored in vector database")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp of ingestion")


class DocumentUploadResponse(BaseModel):
    """Response returned upon successful or skipped document ingestion."""
    status: str = Field(..., examples=["success"])
    message: str = Field(..., examples=["Document indexed successfully"])
    already_indexed: bool = Field(False, description="True if document content already exists in index")
    document: DocumentMetadata


class DocumentListResponse(BaseModel):
    """List of all indexed documents in the system."""
    documents: list[DocumentMetadata]
    total_count: int


class DocumentDeleteResponse(BaseModel):
    """Response returned upon deleting an indexed document."""
    status: str
    message: str
    doc_id: str
