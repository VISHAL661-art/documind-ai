import logging
import re
from typing import List, Tuple
from app.schemas.document import DocumentChunk
from app.config import settings

logger = logging.getLogger(__name__)


class TextChunkerService:
    """
    Splits document text into overlapping chunks while strictly preserving page-level provenance.
    Uses boundary-aware splitting (paragraphs, sentences) to avoid cutting mid-word or mid-sentence.
    """

    @classmethod
    def chunk_document(
        cls,
        doc_id: str,
        document_name: str,
        pages: List[Tuple[int, str]],
        chunk_size: int = settings.DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = settings.DEFAULT_CHUNK_OVERLAP,
    ) -> List[DocumentChunk]:
        """
        Creates semantic chunks across document pages.
        
        Args:
            doc_id: Unique hash of the document.
            document_name: Filename of the document.
            pages: List of (page_number, text) tuples.
            chunk_size: Maximum target character length for each chunk.
            chunk_overlap: Number of overlapping characters between consecutive chunks.
            
        Returns:
            List of DocumentChunk models with metadata.
        """
        if chunk_size <= chunk_overlap:
            raise ValueError(f"chunk_size ({chunk_size}) must be greater than chunk_overlap ({chunk_overlap})")

        all_chunks: List[DocumentChunk] = []
        global_chunk_idx = 0

        for page_num, page_text in pages:
            if not page_text.strip():
                continue

            page_chunks_text = cls._split_text_with_overlap(
                page_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap
            )

            for local_idx, chunk_text in enumerate(page_chunks_text):
                chunk_id = f"{doc_id}_p{page_num}_c{local_idx}"
                all_chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        doc_id=doc_id,
                        document_name=document_name,
                        page_number=page_num,
                        chunk_index=global_chunk_idx,
                        content=chunk_text,
                    )
                )
                global_chunk_idx += 1

        logger.info(f"Generated {len(all_chunks)} chunks for document '{document_name}' ({doc_id})")
        return all_chunks

    @classmethod
    def _split_text_with_overlap(
        cls,
        text: str,
        chunk_size: int,
        chunk_overlap: int,
    ) -> List[str]:
        """
        Splits a single text block into overlapping chunks honoring sentence/word boundaries.
        """
        text = text.strip()
        if len(text) <= chunk_size:
            return [text]

        chunks: List[str] = []
        start = 0
        text_len = len(text)

        # Regex for sentence end boundaries: period, exclamation, or question mark followed by space
        sentence_end_pattern = re.compile(r"([.!?])\s+")

        while start < text_len:
            end = start + chunk_size
            if end >= text_len:
                chunks.append(text[start:].strip())
                break

            # Try to snap 'end' to the closest sentence boundary before 'end'
            candidate_slice = text[start:end]
            matches = list(sentence_end_pattern.finditer(candidate_slice))
            
            if matches and matches[-1].end() > (chunk_size // 2):
                # Found a good sentence end in the latter half of the window
                split_point = start + matches[-1].end()
            else:
                # Fallback: snap to the last space before end
                last_space = candidate_slice.rfind(" ")
                if last_space > (chunk_size // 3):
                    split_point = start + last_space + 1
                else:
                    split_point = end

            chunk_content = text[start:split_point].strip()
            if chunk_content:
                chunks.append(chunk_content)

            # Move forward with overlap
            step = (split_point - start) - chunk_overlap
            if step <= 0:
                step = 1  # Guaranteed forward progress
            start += step

        return chunks
