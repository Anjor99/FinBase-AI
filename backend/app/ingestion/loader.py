
from dataclasses import dataclass
from pathlib import Path

import pymupdf


@dataclass
class DocumentPage:
    content: str
    source: str
    page_number: int


def load_pdf(pdf_path: Path) -> list[DocumentPage]:
    """Extract text from a PDF while preserving page-level information."""
    pages = []

    try:
        with pymupdf.open(pdf_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                content = page.get_text("text").strip()

                if not content:
                    continue

                pages.append(
                    DocumentPage(
                        content=content,
                        source=pdf_path.name,
                        page_number=page_number,
                    )
                )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to extract {pdf_path.name}: {exc}"
        ) from exc

    return pages


def load_documents(directory: Path) -> list[DocumentPage]:
    """Load all PDF files from a directory."""
    pdf_files = sorted(directory.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {directory}"
        )

    documents = []

    for pdf_path in pdf_files:
        pages = load_pdf(pdf_path)
        documents.extend(pages)

        print(
            f"Loaded {pdf_path.name}: "
            f"{len(pages)} pages with extractable text"
        )

    return documents
