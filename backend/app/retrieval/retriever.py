
import re

from weaviate.classes.query import Filter, MetadataQuery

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
        match = re.search(
            r"Q\d{3}\s*:\s*(.*)",
            content,
            flags=re.IGNORECASE,
        )

        if not match:
            return None

        question = match.group(1).split("\n")[0].strip()

        question = re.sub(
            r"\s*\((?:payment incident case|operational case|"
            r"operational inquiry|security case|card operational case|"
            r"wealth product query)\s*\d+\s*\)",
            "",
            question,
            flags=re.IGNORECASE,
        )

        question = question.lower()
        question = re.sub(r"[^\w\s]", " ", question)

        return " ".join(question.split())

    @classmethod
    def deduplicate_results(
        cls,
        results: list[dict],
    ) -> list[dict]:
        unique_results = []
        seen_faqs = set()

        for result in results:
            signature = cls._faq_signature(result["content"])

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

        collection_count = self.vector_store.get_collection_count()

        if collection_count == 0:
            return []

        query_embedding = self.embedding_model.embed_query(
            query.strip()
        )

        candidate_count = min(top_k * 6, collection_count)

        filters = (
            Filter.by_property("domain").equal(domain)
            if domain
            else None
        )

        response = self.vector_store.collection.query.near_vector(
            near_vector=query_embedding,
            limit=candidate_count,
            filters=filters,
            return_metadata=MetadataQuery(distance=True),
        )

        retrieved_chunks = []

        for obj in response.objects:
            properties = obj.properties

            retrieved_chunks.append({
                "id": properties["original_id"],
                "content": properties["content"],
                "metadata": {
                    "source": properties["source"],
                    "domain": properties["domain"],
                    "page_number": properties["page_number"],
                    "section_number": properties["section_number"],
                    "section_title": properties["section_title"],
                    "chunk_index": properties["chunk_index"],
                },
                "distance": obj.metadata.distance,
            })

        unique_chunks = self.deduplicate_results(
            retrieved_chunks
        )

        return unique_chunks[:top_k]
