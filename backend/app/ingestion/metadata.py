
import re
from pathlib import Path


# Known document-to-domain mappings.
DOCUMENT_DOMAINS = {
    "sample_1.pdf": "fixed_deposits",
    "sample_2.pdf": "payments",
    "sample_3.pdf": "credit_cards",
    "sample_4.pdf": "savings_accounts",
    "sample_5.pdf": "personal_loans",
    "sample_6.pdf": "kyc_security",
}


def get_domain(pdf_path: Path) -> str:
    """Identify the product domain using the source PDF."""

    domain = DOCUMENT_DOMAINS.get(pdf_path.name)

    if domain is None:
        raise ValueError(
            f"Unknown document: {pdf_path.name}"
        )

    return domain


def extract_section_heading(text: str) -> tuple[int, str] | None:
    """Extract a section number and its actual heading."""

    match = re.search(
        r"(?m)^\s*Section\s+(\d+)\s*:\s*(.+?)\s*$",
        text
    )

    if not match:
        return None

    section_number = int(match.group(1))
    section_title = match.group(2).strip()

    return section_number, section_title


def classify_section_type(section_title: str) -> str:
    """Classify sections using their actual headings."""

    title = section_title.lower()

    patterns = {
        "faq": ["faq"],
        "fee_schedule": ["schedule of charges", "schedule of fees"],
        "limits": ["limits", "cutoff times"],
        "procedure": [
            "procedure",
            "workflow",
            "operating standards",
            "process",
        ],
        "matrix": ["matrix", "rate slabs"],
        "disputes": ["dispute", "grievance", "chargeback"],
    }

    for section_type, keywords in patterns.items():
        if any(keyword in title for keyword in keywords):
            return section_type

    return "policy"
