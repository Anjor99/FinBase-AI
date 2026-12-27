
from pydantic import BaseModel, Field, field_validator

from app.core.config import config


VALID_DOMAINS = set(config.DOCUMENT_DOMAINS.values())


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    domain: str | None = None

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty.")

        return value

    @field_validator("domain")
    @classmethod
    def validate_domain(cls, value: str | None) -> str | None:
        if value is not None and value not in VALID_DOMAINS:
            raise ValueError(
                f"Invalid domain. Allowed domains: {sorted(VALID_DOMAINS)}"
            )

        return value
