
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever


class HybridRetriever:
    """
    Hybrid retrieval using Reciprocal Rank Fusion (RRF).

    Combines:
    - Dense semantic retrieval
    - BM25 keyword retrieval

    Existing retrievers remain unchanged.
    """

    def __init__(
        self,
        dense_retriever: Retriever,
        bm25_retriever: BM25Retriever,
        rrf_k: int = 60,
        candidate_k: int = 15,
    ):
        if rrf_k <= 0:
            raise ValueError("rrf_k must be greater than zero")

        if candidate_k <= 0:
            raise ValueError("candidate_k must be greater than zero")

        self.dense_retriever = dense_retriever
        self.bm25_retriever = bm25_retriever

        self.rrf_k = rrf_k
        self.candidate_k = candidate_k

    def _fuse_results(
        self,
        dense_results: list[dict],
        bm25_results: list[dict],
    ) -> list[dict]:
        """
        Merge dense and BM25 rankings using RRF.

        Chunks retrieved by both methods receive contributions
        from both rankings.
        """

        fused_results = {}

        rankings = [
            ("dense", dense_results),
            ("bm25", bm25_results),
        ]

        for retriever_name, results in rankings:
            for rank, result in enumerate(results, start=1):
                chunk_id = result["id"]

                if chunk_id not in fused_results:
                    fused_results[chunk_id] = {
                        **result,
                        "rrf_score": 0.0,
                        "dense_rank": None,
                        "bm25_rank": None,
                        "retrieval_sources": [],
                    }

                fused = fused_results[chunk_id]

                # Add this retriever's RRF contribution.
                fused["rrf_score"] += (
                    1.0 / (self.rrf_k + rank)
                )

                # Preserve the original retriever's ranking.
                fused[f"{retriever_name}_rank"] = rank

                if retriever_name not in fused["retrieval_sources"]:
                    fused["retrieval_sources"].append(
                        retriever_name
                    )

                # Preserve scores from both retrievers.
                for score_field in ("distance", "bm25_score"):
                    if score_field in result:
                        fused[score_field] = result[score_field]

        ranked_results = sorted(
            fused_results.values(),
            key=lambda result: result["rrf_score"],
            reverse=True,
        )

        return ranked_results

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        domain: str | None = None,
    ) -> list[dict]:
        """
        Retrieve and fuse candidates from dense and BM25 search.

        Args:
            query: User's search query.
            top_k: Number of final chunks to return.
            domain: Optional metadata filter.

        Returns:
            Ranked hybrid retrieval results.
        """

        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        candidate_k = max(top_k, self.candidate_k)

        # 1. Dense semantic retrieval.
        dense_results = self.dense_retriever.retrieve(
            query=query.strip(),
            top_k=candidate_k,
            domain=domain,
        )

        # 2. BM25 keyword retrieval.
        bm25_results = self.bm25_retriever.retrieve(
            query=query.strip(),
            top_k=candidate_k,
            domain=domain,
        )

        # 3. Fuse rankings using RRF.
        fused_results = self._fuse_results(
            dense_results=dense_results,
            bm25_results=bm25_results,
        )

        # 4. Remove duplicate FAQ questions.
        unique_results = Retriever.deduplicate_results(
            fused_results
        )

        # 5. Return the highest-ranked unique chunks.
        return unique_results[:top_k]
