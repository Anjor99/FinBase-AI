from pathlib import Path

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import SECTION_HEADING_PATTERN


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"

pages = load_documents(PDF_DIR)

print("\n========== DETECTED SECTION HEADINGS ==========")

for page in pages:
    matches = SECTION_HEADING_PATTERN.finditer(page.content)

    for match in matches:
        section_number = int(match.group(1))
        section_title = match.group(2).strip()

        print(
            f"{page.source:<15} "
            f"Page {page.page_number:<3} "
            f"Section {section_number:<3} "
            f"| {section_title}"
        )