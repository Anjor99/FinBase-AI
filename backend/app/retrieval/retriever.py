
import re

from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore


class Retriever:
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
    ):
        self.embedding_model = embedding_model
        self.vector_store = vector_store

    @staticmethod
    def _faq_signature(content: str) -> str | None:
        """
        Extract a normalized FAQ question.

        Ignore FAQ IDs and generated case/query identifiers.
        Use the question as the deduplication key.
        """
        match = re.search(
            r"Q\d{3}\s*:\s*(.*)",
            content,
            flags=re.IGNORECASE,
        )

        if not match:
            return None

        # Extract the question, which appears before the answer.
        question = match.group(1).split("\n")[0].strip()

        # Remove generated identifiers, including wrapped case labels.
        question = re.sub(
            r"\s*\((?:payment incident case|operational case|"
            r"operational inquiry|security case|card operational case|"
            r"wealth product query)\s*\d+\s*\)",
            "",
            question,
            flags=re.IGNORECASE,
        )

        # Normalize punctuation and whitespace.
        question = question.lower()
        question = re.sub(r"[^\w\s]", " ", question)

        return " ".join(question.split())

    @classmethod
    def deduplicate_results(
        cls,
        results: list[dict],
    ) -> list[dict]:
        """
        Remove repeated FAQ questions while retaining policy chunks.
        Preserve retrieval ranking.
        """
        unique_results = []
        seen_faqs = set()

        for result in results:
            signature = cls._faq_signature(result["content"])

            # Non-FAQ policy chunks are never deduplicated here.
            if signature is None:
                unique_results.append(result)
                continue

            if signature in seen_faqs:
                continue

            seen_faqs.add(signature)
            unique_results.append(result)

        return unique_results

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        domain: str | None = None,
    ) -> list[dict]:
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        query_embedding = self.embedding_model.embed_query(
            query.strip()
        )

        where = {"domain": domain} if domain else None

        # Retrieve extra candidates to compensate for duplicate FAQs.
        collection_count = self.vector_store.collection.count()

        if collection_count == 0:
            return []

        candidate_count = min(top_k * 6, collection_count)

        results = self.vector_store.collection.query(
            query_embeddings=[query_embedding],
            n_results=candidate_count,
            where=where,
            include=[
                "documents",
                "metadatas",
                "distances",
            ],
        )

        retrieved_chunks = []

        if not results["ids"] or not results["ids"][0]:
            return retrieved_chunks

        for index, chunk_id in enumerate(results["ids"][0]):
            retrieved_chunks.append({
                "id": chunk_id,
                "content": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            })

        unique_chunks = self.deduplicate_results(
            retrieved_chunks
        )

        return unique_chunks[:top_k]
