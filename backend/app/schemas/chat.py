from typing import Optional
from pydantic import BaseModel, Field


class Citation(BaseModel):
    """Source passage cited in the generated answer."""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    doc_id: str = Field(..., description="Document identifier")
    document_name: str = Field(..., description="Document filename")
    page_number: int = Field(..., description="1-indexed page number")
    snippet: str = Field(..., description="Context passage excerpt")
    similarity_score: float = Field(..., description="Cosine similarity score (0.0 to 1.0)")


class ChatQueryRequest(BaseModel):
    """User query request for the RAG pipeline."""
    query: str = Field(..., min_length=2, max_length=1500, description="The user's question", examples=["What are the key findings of the report?"])
    doc_id: Optional[str] = Field(None, description="Optional document ID to restrict search; None queries across all indexed documents")
    top_k: Optional[int] = Field(4, ge=1, le=10, description="Max number of relevant chunks to retrieve")
    similarity_threshold: Optional[float] = Field(0.30, ge=0.0, le=1.0, description="Minimum similarity score cutoff")


class ChatQueryResponse(BaseModel):
    """Grounded answer with citations and retrieval metadata."""
    query: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    sufficient_evidence: bool = Field(..., description="False if retrieved context was insufficient to answer the question")
    latency_ms: float = Field(..., description="Total pipeline latency in milliseconds")
    model_used: str = Field(..., description="Model name or generation strategy used")


class ClearChatResponse(BaseModel):
    """Response returned when clearing chat session state."""
    status: str
    message: str
