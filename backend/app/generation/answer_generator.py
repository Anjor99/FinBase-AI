from collections.abc import AsyncIterator
from starlette.concurrency import run_in_threadpool

from app.generation.context_builder import ContextBuilder
from app.generation.prompt import build_messages
from app.llm.groq_client import GroqClient


class AnswerGenerator:
    """Retrieval-grounded answer generation with incremental LLM output."""

    def __init__(
        self,
        retriever,
        llm_client: GroqClient,
        *,
        top_k: int = 5,
        max_context_chars: int = 18000,
        temperature: float = 0.1,
        max_tokens: int = 1200,
    ) -> None:
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")
        if max_context_chars <= 0:
            raise ValueError("max_context_chars must be greater than zero")

        self.retriever = retriever
        self.llm_client = llm_client
        self.top_k = top_k
        self.max_context_chars = max_context_chars
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.context_builder = ContextBuilder()

    async def prepare(
        self,
        question: str,
        domain: str | None = None,
    ) -> tuple[list[dict[str, str]], list[dict]]:
        """Retrieve evidence and prepare model messages and source metadata."""
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # HybridRetriever is synchronous and performs embedding/DB work.
        chunks = await run_in_threadpool(
            self.retriever.retrieve,
            question.strip(),
            self.top_k,
            domain,
        )

        if not chunks:
            return [], []

        context, sources = self.context_builder.build(chunks)

        # Keep the context bounded without changing source IDs.
        if len(context) > self.max_context_chars:
            context = context[: self.max_context_chars]

        messages = build_messages(question.strip(), context)
        return messages, sources

    async def stream_answer(
        self,
        question: str,
        domain: str | None = None,
    ) -> tuple[list[dict], AsyncIterator[str]]:
        """
        Prepare retrieval once and return sources plus a token iterator.

        Empty sources means the caller should abstain without calling Groq.
        """
        messages, sources = await self.prepare(question, domain)

        if not sources:
            async def abstention() -> AsyncIterator[str]:
                yield (
                    "I couldn't find relevant information in the available "
                    "policy documents to answer that question."
                )
            return sources, abstention()

        token_stream = self.llm_client.stream_chat(
            messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return sources, token_stream
