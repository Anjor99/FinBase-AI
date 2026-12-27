from collections.abc import AsyncIterator
from typing import Any

from groq import AsyncGroq

from app.core.config import config


class GroqClient:
    """Small async wrapper around Groq chat completions."""

    def __init__(self) -> None:
        settings = config.LLM_MODEL
        provider = (settings.get("PROVIDER") or "").strip().lower()
        api_key = settings.get("API_KEY")
        self.model = settings.get("NAME")

        if provider != "groq":
            raise ValueError(
                f"Unsupported LLM provider: {provider or 'not configured'}. "
                "Set LLM_PROVIDER=groq."
            )
        if not api_key:
            raise ValueError("LLM_API_KEY is not configured.")
        if not self.model:
            raise ValueError("LLM_MODEL is not configured.")

        self.client = AsyncGroq(api_key=api_key)

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.1,
        max_tokens: int = 1200,
    ) -> AsyncIterator[str]:
        """Yield text deltas from a streaming Groq chat completion."""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta
            content: Any = delta.content

            if isinstance(content, str) and content:
                yield content

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self.client.close()
