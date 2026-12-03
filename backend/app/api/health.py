from fastapi import APIRouter
from app.config import settings
from app.services.vector_store import vector_store
from app.services.llm_service import llm_service

router = APIRouter(tags=["Health"])


@router.get("/health", summary="System Health & Readiness Check")
async def health_check():
    """Returns application health status, vector store counts, and LLM availability."""
    doc_count = len(vector_store.list_documents())
    vector_count = vector_store.collection.count()
    has_api_key = bool(llm_service.api_key and llm_service.api_key.strip())

    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "indexed_documents": doc_count,
        "indexed_vectors": vector_count,
        "llm_live_enabled": has_api_key,
        "llm_model": settings.GEMINI_MODEL if has_api_key else "fallback-grounded-mock",
        "embedding_model": settings.EMBEDDING_MODEL_NAME,
    }
