
from pathlib import Path

from app.ingestion.loader import load_documents


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"

documents = load_documents(PDF_DIR)

print(f"\nTotal extracted pages: {len(documents)}")

print("\nFirst extracted page:")
print(f"Source: {documents[0].source}")
print(f"Page: {documents[0].page_number}")
print(f"Characters: {len(documents[0].content)}")
print(f"\nPreview:\n{documents[0].content[:1000]}")

sample_page = next(
    page for page in documents
    if page.source == "sample_1.pdf"
    and page.page_number == 2
)

print("\n--- SAMPLE 1, PAGE 2 ---")
print(sample_page.content[:3000])