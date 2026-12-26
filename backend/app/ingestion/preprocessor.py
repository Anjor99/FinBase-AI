
from dataclasses import dataclass
import re

from app.ingestion.loader import DocumentPage
from app.core.config import config

# Matches actual body headings, not TOC entries.
SECTION_HEADING_PATTERN = re.compile(
    r"(?m)^[ \t]*Section[ \t]+(\d+)[ \t]*:[ \t]*(.+?)[ \t]*$"
)


@dataclass
class SectionSegment:
    content: str
    domain: str
    source: str
    page_number: int
    section_number: int
    section_title: str


def get_domain(source: str) -> str:
    """Return the product domain associated with a PDF."""
    domain = config.DOCUMENT_DOMAINS.get(source)

    if domain is None:
        raise ValueError(f"Unknown document: {source}")

    return domain


def preprocess_pages(
    pages: list[DocumentPage],
) -> list[SectionSegment]:
    """
    Split page text into section-aware segments.

    Sections can span pages. The active section is carried
    forward until another section heading is encountered.
    """
    segments = []

    current_section_number = None
    current_section_title = None

    for page in pages:
        domain = get_domain(page.source)
        text = page.content

        headings = list(SECTION_HEADING_PATTERN.finditer(text))

        # Ignore content before the first actual section heading.
        # This excludes document covers and tables of contents.
        if not headings and current_section_number is None:
            continue

        page_segments = []

        if not headings:
            # This page continues the previous section.
            page_segments.append(
                (
                    text,
                    current_section_number,
                    current_section_title,
                )
            )
        else:
            # Preserve content belonging to the active section
            # before the first new heading on this page.
            first_heading_start = headings[0].start()

            if first_heading_start > 0 and current_section_number is not None:
                preceding_text = text[:first_heading_start].strip()

                if preceding_text:
                    page_segments.append(
                        (
                            preceding_text,
                            current_section_number,
                            current_section_title,
                        )
                    )

            # Split the page at every actual section heading.
            for index, heading in enumerate(headings):
                start = heading.start()
                end = (
                    headings[index + 1].start()
                    if index + 1 < len(headings)
                    else len(text)
                )

                section_text = text[start:end].strip()

                current_section_number = int(heading.group(1))
                current_section_title = normalize_section_title(
                    heading.group(2).strip(),
                    current_section_number,
                )

                if section_text:
                    page_segments.append(
                        (
                            section_text,
                            current_section_number,
                            current_section_title,
                        )
                    )

        for content, section_number, section_title in page_segments:
            if not content.strip():
                continue

            segments.append(
                SectionSegment(
                    content=content,
                    domain=domain,
                    source=page.source,
                    page_number=page.page_number,
                    section_number=section_number,
                    section_title=section_title,
                )
            )

    return segments

def normalize_section_title(title: str, section_number: int) -> str:
    suffix = rf"\s+{section_number}$"
    return re.sub(suffix, "", title).strip()