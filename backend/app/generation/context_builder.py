from collections.abc import Iterable


class ContextBuilder:
    """Build a compact, traceable context from hybrid retrieval results."""

    @staticmethod
    def build(
        retrieved_chunks: Iterable[dict],
    ) -> tuple[str, list[dict]]:
        context_parts: list[str] = []
        sources: list[dict] = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk.get("metadata") or {}
            source_id = f"S{index}"

            source = {
                "id": source_id,
                "document": metadata.get("source", "Unknown document"),
                "page": metadata.get("page_number"),
                "section": metadata.get("section_title"),
                "section_number": metadata.get("section_number"),
                "chunk_id": chunk.get("id"),
            }
            sources.append(source)

            context_parts.append(
                f"[{source_id}]\n"
                f"Document: {source['document']}\n"
                f"Page: {source['page']}\n"
                f"Section: {source['section'] or 'Not specified'}\n"
                f"Content:\n{chunk.get('content', '').strip()}"
            )

        return "\n\n---\n\n".join(context_parts), sources
