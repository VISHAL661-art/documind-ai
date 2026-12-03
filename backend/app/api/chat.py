import logging
from fastapi import APIRouter, HTTPException, status
from app.schemas.chat import ChatQueryRequest, ChatQueryResponse, ClearChatResponse
from app.services.rag_pipeline import rag_pipeline

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/query", response_model=ChatQueryResponse, summary="Ask a question grounded in indexed documents")
async def ask_question(request: ChatQueryRequest):
    """
    RAG pipeline endpoint:
    1. Embeds the user question.
    2. Retrieves top-k semantically relevant chunks from ChromaDB.
    3. Filters by similarity threshold.
    4. Formulates grounded context prompt.
    5. Queries Gemini LLM (or mock grounded fallback).
    6. Returns generated answer with source citations (doc name, page, snippet, score).
    """
    try:
        response = rag_pipeline.answer_query(request)
        return response
    except Exception as e:
        logger.error(f"Error in RAG pipeline query: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while answering your question. Please try again.",
        )


@router.post("/clear", response_model=ClearChatResponse, summary="Clear active chat conversation")
async def clear_chat():
    """Clears the active session state."""
    logger.info("Chat session reset requested.")
    return ClearChatResponse(
        status="success",
        message="Chat conversation state reset successfully.",
    )
