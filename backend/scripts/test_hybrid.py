
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever


def main():
    print("Initializing retrieval components...")

    embedding_model = EmbeddingModel()
    vector_store = VectorStore()

    dense_retriever = Retriever(
        embedding_model,
        vector_store,
    )

    bm25_retriever = BM25Retriever(
        vector_store,
    )

    hybrid_retriever = HybridRetriever(
        dense_retriever=dense_retriever,
        bm25_retriever=bm25_retriever,
        rrf_k=60,
        candidate_k=15,
    )

    print(
        f"\nKnowledge base chunks: "
        f"{vector_store.get_collection_count()}"
    )

    query = "What is the minimum balance required?"
    domain = "savings_accounts"

    print(f"\nQuery: {query}")
    print(f"Domain: {domain}")

    results = hybrid_retriever.retrieve(
        query=query,
        top_k=5,
        domain=domain,
    )

    print("\nHYBRID RETRIEVAL RESULTS")
    print("=" * 80)

    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nRank: {rank}")
        print(f"Chunk ID: {result['id']}")
        print(f"RRF Score: {result['rrf_score']:.6f}")
        print(f"Dense Rank: {result['dense_rank']}")
        print(f"BM25 Rank: {result['bm25_rank']}")
        print(f"Sources: {result['retrieval_sources']}")
        print(f"Document: {metadata['source']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Section: {metadata['section_title']}")
        print(f"Content:\n{result['content'][:500]}")
        print("-" * 80)


if __name__ == "__main__":
    main()
