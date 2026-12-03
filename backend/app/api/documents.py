import logging
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.config import settings
from app.schemas.document import (
    DocumentUploadResponse,
    DocumentListResponse,
    DocumentDeleteResponse,
    DocumentMetadata,
)
from app.services.pdf_parser import PDFParserService, PDFParseException
from app.services.chunker import TextChunkerService
from app.services.embedding_service import embedding_service
from app.services.vector_store import vector_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse, summary="Upload and Index PDF")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Accepts a PDF file upload, extracts text per page, validates extractable content,
    creates overlapping chunks, generates sentence embeddings, and stores in ChromaDB.
    """
    # 1. Validate file extension and MIME type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file extension. Only .pdf files are supported. Received '{file.filename}'",
        )

    # 2. Read file bytes and validate size
    try:
        content_bytes = await file.read()
    except Exception as e:
        logger.error(f"Error reading upload file: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to read uploaded file.",
        )

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if len(content_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB.",
        )

    # 3. Deduplication check via SHA-256 hash
    file_hash = PDFParserService.compute_sha256(content_bytes)
    doc_id = file_hash[:16]

    if vector_store.is_document_indexed(doc_id):
        existing_doc = vector_store.get_document(doc_id)
        logger.info(f"Document '{file.filename}' already indexed with ID {doc_id}.")
        return DocumentUploadResponse(
            status="success",
            message=f"Document '{file.filename}' is already indexed in the knowledge base.",
            already_indexed=True,
            document=existing_doc,
        )

    # 4. Extract text per page
    try:
        _, extracted_pages = PDFParserService.extract_text_pages(content_bytes, file.filename)
    except PDFParseException as e:
        logger.warning(f"Validation failure for '{file.filename}': {str(e)}")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error parsing PDF '{file.filename}': {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while parsing the document.",
        )

    # 5. Chunk the document
    try:
        chunks = TextChunkerService.chunk_document(
            doc_id=doc_id,
            document_name=file.filename,
            pages=extracted_pages,
            chunk_size=settings.DEFAULT_CHUNK_SIZE,
            chunk_overlap=settings.DEFAULT_CHUNK_OVERLAP,
        )
    except Exception as e:
        logger.error(f"Chunking error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to chunk document text.",
        )

    if not chunks:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No valid text chunks could be produced from this document.",
        )

    # 6. Generate Embeddings
    try:
        chunk_texts = [c.content for c in chunks]
        embeddings = embedding_service.embed_batch(chunk_texts)
    except Exception as e:
        logger.error(f"Embedding generation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate vector embeddings for document chunks.",
        )

    # 7. Index in ChromaDB & Register Metadata
    doc_metadata = DocumentMetadata(
        doc_id=doc_id,
        filename=file.filename,
        file_size_bytes=len(content_bytes),
        file_hash=file_hash,
        page_count=len(extracted_pages),
        chunk_count=len(chunks),
        created_at=datetime.utcnow(),
    )

    try:
        vector_store.add_document(
            metadata=doc_metadata,
            chunks=chunks,
            embeddings=embeddings,
        )
    except Exception as e:
        logger.error(f"Storage error in ChromaDB: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store document vectors into the vector database.",
        )

    logger.info(f"Document '{file.filename}' ({doc_id}) successfully indexed: {len(chunks)} chunks.")
    return DocumentUploadResponse(
        status="success",
        message=f"Successfully indexed '{file.filename}' ({len(chunks)} chunks across {len(extracted_pages)} pages).",
        already_indexed=False,
        document=doc_metadata,
    )


@router.get("", response_model=DocumentListResponse, summary="List Indexed Documents")
async def list_documents():
    """Returns metadata for all documents currently indexed in DocuMind."""
    docs = vector_store.list_documents()
    return DocumentListResponse(documents=docs, total_count=len(docs))


@router.delete("/{doc_id}", response_model=DocumentDeleteResponse, summary="Delete Document and Vectors")
async def delete_document(doc_id: str):
    """Deletes an indexed document and all of its associated vector chunks from ChromaDB."""
    success = vector_store.delete_document(doc_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID '{doc_id}' not found.",
        )
    return DocumentDeleteResponse(
        status="success",
        message=f"Document '{doc_id}' and all associated vector embeddings have been deleted.",
        doc_id=doc_id,
    )
