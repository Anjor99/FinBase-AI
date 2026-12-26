
from collections import Counter
from pathlib import Path

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages
from app.ingestion.chunker import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    chunk_segments,
    split_text,
)


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"


# 1. Run the ingestion and preprocessing pipeline.
pages = load_documents(PDF_DIR)
segments = preprocess_pages(pages)
chunks = chunk_segments(segments)


# 2. Basic statistics.
print("\n========== CHUNKING SUMMARY ==========")
print(f"Pages: {len(pages)}")
print(f"Section segments: {len(segments)}")
print(f"Total chunks: {len(chunks)}")
print(f"Configured chunk size: {CHUNK_SIZE}")
print(f"Configured overlap: {CHUNK_OVERLAP}")

lengths = [len(chunk.content) for chunk in chunks]

print(f"Smallest chunk: {min(lengths)} characters")
print(f"Largest chunk: {max(lengths)} characters")
print(f"Average chunk: {sum(lengths) / len(lengths):.2f} characters")


# 3. Validate chunk sizes.
oversized = [
    chunk for chunk in chunks
    if len(chunk.content) > CHUNK_SIZE
]

empty_chunks = [
    chunk for chunk in chunks
    if not chunk.content.strip()
]

print("\n========== SIZE VALIDATION ==========")
print(f"Oversized chunks: {len(oversized)}")
print(f"Empty chunks: {len(empty_chunks)}")

assert not oversized, "Found chunks larger than configured size"
assert not empty_chunks, "Found empty chunks"


# 4. Validate metadata preservation.
missing_metadata = [
    chunk for chunk in chunks
    if not all([
        chunk.domain,
        chunk.source,
        chunk.page_number > 0,
        chunk.section_number > 0,
        chunk.section_title,
    ])
]

print("\n========== METADATA VALIDATION ==========")
print(f"Chunks missing metadata: {len(missing_metadata)}")

assert not missing_metadata, "Some chunks have incomplete metadata"


# 5. Validate section isolation.
segment_keys = {
    (
        segment.source,
        segment.page_number,
        segment.section_number,
        segment.domain,
        segment.section_title,
    )
    for segment in segments
}

invalid_sections = [
    chunk for chunk in chunks
    if (
        chunk.source,
        chunk.page_number,
        chunk.section_number,
        chunk.domain,
        chunk.section_title,
    ) not in segment_keys
]

print(f"Chunks with unknown section metadata: {len(invalid_sections)}")

assert not invalid_sections, "Chunk references an unknown section"



# 6. Validate overlap using unique characters.
sample_text = "".join(
    chr(0x4E00 + i) for i in range(2500)
)

sample_chunks = split_text(
    sample_text,
    chunk_size=1000,
    overlap=150,
)

expected_starts = [0, 850, 1700]
actual_starts = []

search_from = 0

for chunk in sample_chunks:
    position = sample_text.find(chunk, search_from)

    assert position != -1, "Chunk not found in original text"

    actual_starts.append(position)

    # Allow the next chunk to start inside the previous chunk.
    search_from = position + 1

print("\n========== OVERLAP VALIDATION ==========")
print(f"Synthetic chunks: {[len(c) for c in sample_chunks]}")
print(f"Chunk starting positions: {actual_starts}")

assert actual_starts == expected_starts, (
    f"Expected {expected_starts}, got {actual_starts}"
)

for i in range(len(actual_starts) - 1):
    current_end = actual_starts[i] + len(sample_chunks[i])
    actual_overlap = current_end - actual_starts[i + 1]

    assert actual_overlap == 150, (
        f"Expected 150 overlap, got {actual_overlap}"
    )

print("Synthetic overlap validation passed.")

# 7. Chunk distribution by document.
print("\n========== CHUNKS BY DOCUMENT ==========")

counts = Counter(chunk.source for chunk in chunks)

for source, count in sorted(counts.items()):
    print(f"{source}: {count} chunks")


# 8. Inspect sample chunks.
print("\n========== SAMPLE CHUNKS ==========")

for chunk in chunks[:5]:
    print("\n------------------------------")
    print(f"Source: {chunk.source}")
    print(f"Page: {chunk.page_number}")
    print(f"Domain: {chunk.domain}")
    print(f"Section: {chunk.section_number}")
    print(f"Title: {chunk.section_title}")
    print(f"Chunk index: {chunk.chunk_index}")
    print(f"Characters: {len(chunk.content)}")
    print(f"Preview:\n{chunk.content[:300]}")


print("\nAll chunker validations passed.")
