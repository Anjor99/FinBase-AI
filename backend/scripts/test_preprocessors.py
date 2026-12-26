
from pathlib import Path
from collections import Counter

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"

# Step 1: Extract PDF pages.
pages = load_documents(PDF_DIR)

# Step 2: Split pages into section-aware segments.
segments = preprocess_pages(pages)

print("\n--- PREPROCESSING SUMMARY ---")
print(f"Extracted pages: {len(pages)}")
print(f"Section segments: {len(segments)}")

print("\n--- SEGMENTS BY DOCUMENT ---")

document_counts = Counter(segment.source for segment in segments)

for source, count in sorted(document_counts.items()):
    print(f"{source}: {count} segments")

print("\n--- FIRST 10 SEGMENTS ---")

for segment in segments[:10]:
    print("\n------------------------------")
    print(f"Source: {segment.source}")
    print(f"Page: {segment.page_number}")
    print(f"Domain: {segment.domain}")
    print(f"Section: {segment.section_number}")
    print(f"Title: {segment.section_title}")
    print(f"Characters: {len(segment.content)}")
    print(f"Preview:\n{segment.content[:400]}")

print("\n--- VALIDATION ---")

missing_metadata = [
    segment for segment in segments
    if not segment.domain
    or not segment.source
    or not segment.section_title
    or not segment.content.strip()
]

print(f"Segments missing required fields: {len(missing_metadata)}")

for source in sorted(document_counts):
    section_numbers = sorted({
        segment.section_number
        for segment in segments
        if segment.source == source
    })

    print(f"{source}: sections detected {section_numbers}")
