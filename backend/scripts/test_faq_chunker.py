from collections import Counter

from app.core.config import config
from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages
from app.ingestion.chunker import (
    FAQ_PATTERN,
    chunk_segments,
    split_faq_entries,
)


RAW_DIR = config.DATA_DIR / "raw"  # Adjust if your config uses another path.


def main():
    pages = load_documents(RAW_DIR)
    segments = preprocess_pages(pages)
    chunks = chunk_segments(segments)

    faq_segments = [
        segment
        for segment in segments
        if FAQ_PATTERN.search(segment.content)
    ]

    faq_chunks = [
        chunk
        for chunk in chunks
        if FAQ_PATTERN.search(chunk.content)
    ]

    print("\n--- FAQ-aware chunking results ---")
    print(f"Pages loaded:       {len(pages)}")
    print(f"Section segments:   {len(segments)}")
    print(f"FAQ segments:       {len(faq_segments)}")
    print(f"Total chunks:       {len(chunks)}")
    print(f"FAQ chunks:         {len(faq_chunks)}")
    print(f"Non-FAQ chunks:     {len(chunks) - len(faq_chunks)}")

    print("\n--- Per-document results ---")

    counts = Counter(chunk.source for chunk in chunks)
    faq_counts = Counter(chunk.source for chunk in faq_chunks)

    for source in sorted(counts):
        print(
            f"{source}: {counts[source]} total chunks, "
            f"{faq_counts[source]} FAQ chunks"
        )

    # Check that FAQ chunks generally contain one question marker.
    marker_counts = [
        len(FAQ_PATTERN.findall(chunk.content))
        for chunk in faq_chunks
    ]

    multiple_faq_markers = sum(count > 1 for count in marker_counts)

    print("\n--- FAQ integrity checks ---")
    print(f"FAQ chunks with multiple question markers: {multiple_faq_markers}")

    oversized = [chunk for chunk in chunks if len(chunk.content) > 1000]
    missing_metadata = [
        chunk
        for chunk in chunks
        if not all([
            chunk.source,
            chunk.domain,
            chunk.page_number,
            chunk.section_number,
            chunk.section_title,
        ])
    ]

    print(f"Chunks over 1000 characters: {len(oversized)}")
    print(f"Chunks with missing metadata: {len(missing_metadata)}")

    print("\n--- Sample FAQ chunks ---")

    for chunk in faq_chunks[:5]:
        print("\n" + "=" * 70)
        print(
            f"{chunk.source} | Page {chunk.page_number} | "
            f"Section {chunk.section_number} | "
            f"{len(chunk.content)} characters"
        )
        print(chunk.content[:1000])

    assert len(pages) == 152, "Unexpected page count"
    assert len(faq_chunks) > 0, "No FAQ chunks were generated"
    assert not missing_metadata, "Some chunks have missing metadata"
    
    # Every FAQ chunk should have exactly one question marker.
    faq_marker_counts = [
        len(FAQ_PATTERN.findall(chunk.content))
        for chunk in faq_chunks
    ]

    faq_chunks_with_multiple_markers = sum(
        count != 1 for count in faq_marker_counts
    )

    # Verify that every Chroma document ID will be unique.
    chunk_ids = [
        f"{chunk.source}:{chunk.page_number}:"
        f"{chunk.section_number}:{chunk.chunk_index}"
        for chunk in chunks
    ]

    duplicate_ids = len(chunk_ids) - len(set(chunk_ids))

    print(
        "FAQ chunks without exactly one question marker:",
        faq_chunks_with_multiple_markers,
    )
    print("Duplicate chunk IDs:", duplicate_ids)

    assert faq_chunks_with_multiple_markers == 0
    assert duplicate_ids == 0

    print("\nFAQ chunking validation completed.")


if __name__ == "__main__":
    main()