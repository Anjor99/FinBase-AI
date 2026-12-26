
from dataclasses import dataclass

from app.ingestion.preprocessor import SectionSegment
from app.core.config import config


CHUNK_SIZE = config.CHUNK["SIZE"]
CHUNK_OVERLAP = config.CHUNK["OVERLAP"]


@dataclass
class DocumentChunk:
    content: str
    domain: str
    source: str
    page_number: int
    section_number: int
    section_title: str
    chunk_index: int



def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        hard_end = min(start + chunk_size, text_length)
        end = hard_end

        if hard_end < text_length:
            paragraph_boundary = text.rfind("\n\n", start, hard_end)
            sentence_boundary = text.rfind(". ", start, hard_end)

            boundary = max(paragraph_boundary, sentence_boundary)

            # Only use a boundary if it leaves enough room
            # for the next chunk to make forward progress.
            minimum_end = start + overlap + 1

            if boundary >= minimum_end:
                end = boundary + (
                    2 if boundary == sentence_boundary else 1
                )

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - overlap

        # Defensive check: guarantee forward progress.
        if next_start <= start:
            next_start = hard_end - overlap

        start = next_start

    return chunks



def chunk_segments(
    segments: list[SectionSegment],
) -> list[DocumentChunk]:

    document_chunks = []

    for segment in segments:
        text_chunks = split_text(segment.content)

        for index, content in enumerate(text_chunks):
            document_chunks.append(
                DocumentChunk(
                    content=content,
                    domain=segment.domain,
                    source=segment.source,
                    page_number=segment.page_number,
                    section_number=segment.section_number,
                    section_title=segment.section_title,
                    chunk_index=index,
                )
            )

    return document_chunks
