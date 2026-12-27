
import re

from rank_bm25 import BM25Okapi

from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever


class BM25Retriever:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.documents = []
        self.indexes = {}

        self._load_documents()

    @staticmethod
    def tokenize(text: str) -> list[str]:
        return re.findall(r"\b[a-z0-9]+\b", text.lower())

    def _load_documents(self):
        """Load all indexed chunks from ChromaDB."""

        results = self.vector_store.collection.get(
            include=["documents", "metadatas"]
        )

        ids = results["ids"]
        contents = results["documents"]
        metadatas = results["metadatas"]

        self.documents = [
            {
                "id": ids[i],
                "content": contents[i],
                "metadata": metadatas[i],
            }
            for i in range(len(ids))
        ]

        print(f"BM25 loaded {len(self.documents)} documents.")

    def _get_index(self, domain: str | None = None):
        """Build and cache a BM25 index for a domain."""

        if domain not in self.indexes:
            documents = [
                doc for doc in self.documents
                if domain is None or doc["metadata"]["domain"] == domain
            ]

            if not documents:
                return None, []

            tokenized_corpus = [
                self.tokenize(doc["content"])
                for doc in documents
            ]

            index = BM25Okapi(tokenized_corpus)

            self.indexes[domain] = (index, documents)

        return self.indexes[domain]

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

        index, documents = self._get_index(domain)

        if index is None:
            return []

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        scores = index.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )

        # Retrieve extra candidates to compensate for duplicate FAQs.
        candidate_count = min(top_k * 6, len(ranked_indices))

        results = []

        for i in ranked_indices[:candidate_count]:
            doc = documents[i]

            results.append({
                "id": doc["id"],
                "content": doc["content"],
                "metadata": doc["metadata"],
                "bm25_score": float(scores[i]),
            })

        unique_results = Retriever.deduplicate_results(results)

        return unique_results[:top_k]
