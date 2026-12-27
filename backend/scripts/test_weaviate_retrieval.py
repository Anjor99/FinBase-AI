
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever


def main():
    vector_store = VectorStore()

    try:
        print("Weaviate count:", vector_store.get_collection_count())

        embedding_model = EmbeddingModel()

        dense = Retriever(
            embedding_model=embedding_model,
            vector_store=vector_store,
        )

        bm25 = BM25Retriever(vector_store)

        hybrid = HybridRetriever(
            dense_retriever=dense,
            bm25_retriever=bm25,
            rrf_k=60,
            candidate_k=15,
        )

        query = "What are the interest rates for fixed deposits?"

        for name, retriever in [
            ("DENSE", dense),
            ("BM25", bm25),
            ("HYBRID", hybrid),
        ]:
            print(f"\n===== {name} =====")

            results = retriever.retrieve(
                query=query,
                top_k=5,
                domain="fixed_deposits",
            )

            for rank, result in enumerate(results, start=1):
                print(
                    f"{rank}. {result['id']} | "
                    f"{result['metadata']['section_title']}"
                )
                print(f"   Score: {result.get('rrf_score', result.get('distance', result.get('bm25_score')))}")

        print("\nRetrieval test completed.")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
