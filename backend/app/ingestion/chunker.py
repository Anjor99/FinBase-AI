import re
from dataclasses import dataclass

from app.ingestion.preprocessor import SectionSegment


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Matches FAQ identifiers such as Q001:, Q011:, Q100:.
FAQ_PATTERN = re.compile(r"(?<![A-Za-z0-9])(Q\d{3})\s*:")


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
        raise ValueError("overlap must be between zero and chunk_size")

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

            minimum_end = start + overlap + 1

            if boundary >= minimum_end:
                end = boundary + (2 if boundary == sentence_boundary else 1)

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - overlap

        if next_start <= start:
            next_start = hard_end - overlap

        start = next_start

    return chunks


def is_faq_segment(segment: SectionSegment) -> bool:
    """Identify FAQ sections, including pages without a Q marker."""
    return (
        "FAQ" in segment.section_title.upper()
        or FAQ_PATTERN.search(segment.content) is not None
    )


def split_faq_entries(
    segments: list[SectionSegment],
) -> list[tuple[str, int]]:
    """
    Merge consecutive FAQ pages before splitting.

    Returns (FAQ content, question start page).
    This keeps answers intact when they continue onto another page.
    """
    if not segments:
        return []

    combined_parts = []
    page_ranges = []
    current_position = 0

    for segment in segments:
        content = segment.content.strip()
        if not content:
            continue

        if combined_parts:
            combined_parts.append("\n\n")
            current_position += 2

        start = current_position
        combined_parts.append(content)
        current_position += len(content)

        page_ranges.append(
            (start, current_position, segment.page_number)
        )

    combined_text = "".join(combined_parts)
    matches = list(FAQ_PATTERN.finditer(combined_text))

    if not matches:
        return []

    entries = []
    prefix = combined_text[:matches[0].start()].strip()

    for index, match in enumerate(matches):
        start = match.start()
        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(combined_text)
        )

        content = combined_text[start:end].strip()

        if index == 0 and prefix:
            content = f"{prefix}\n{content}"

        # Page where this FAQ question begins.
        page_number = next(
            (
                page
                for range_start, range_end, page in page_ranges
                if range_start <= start < range_end
            ),
            segments[0].page_number,
        )

        if content:
            entries.append((content, page_number))

    return entries


def chunk_segments(
    segments: list[SectionSegment],
) -> list[DocumentChunk]:

    document_chunks = []

    # Keep chunk IDs unique within source/page/section.
    chunk_counters = {}

    def add_chunks(
        segment: SectionSegment,
        contents: list[str],
        page_number: int,
    ) -> None:
        key = (
            segment.source,
            page_number,
            segment.section_number,
        )

        for content in contents:
            if not content.strip():
                continue

            chunk_index = chunk_counters.get(key, 0)

            document_chunks.append(
                DocumentChunk(
                    content=content,
                    domain=segment.domain,
                    source=segment.source,
                    page_number=page_number,
                    section_number=segment.section_number,
                    section_title=segment.section_title,
                    chunk_index=chunk_index,
                )
            )

            chunk_counters[key] = chunk_index + 1

    pending_faq_segments = []

    def flush_faq_segments():
        if not pending_faq_segments:
            return

        faq_entries = split_faq_entries(pending_faq_segments)

        if faq_entries:
            first_segment = pending_faq_segments[0]

            for content, page_number in faq_entries:
                if len(content) <= CHUNK_SIZE:
                    contents = [content]
                else:
                    # Fallback for unusually long FAQ entries.
                    contents = split_text(content)

                add_chunks(first_segment, contents, page_number)

        pending_faq_segments.clear()

    for segment in segments:
        if is_faq_segment(segment):
            # Merge only consecutive pages from the same FAQ section.
            if pending_faq_segments:
                previous = pending_faq_segments[-1]

                same_section = (
                    previous.source == segment.source
                    and previous.section_number == segment.section_number
                    and previous.section_title == segment.section_title
                )

                if not same_section:
                    flush_faq_segments()

            pending_faq_segments.append(segment)

        else:
            flush_faq_segments()

            contents = split_text(segment.content)
            add_chunks(segment, contents, segment.page_number)

    flush_faq_segments()

    return document_chunks