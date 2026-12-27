
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_retriever import BM25Retriever


def main():
    vector_store = VectorStore()
    retriever = BM25Retriever(vector_store)

    query = "What is the minimum balance required?"

    results = retriever.retrieve(
        query=query,
        top_k=5,
        domain="savings_accounts",
    )

    print(f"\nQuery: {query}")
    print(f"Results: {len(results)}")

    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nRank: {rank}")
        print(f"BM25 Score: {result['bm25_score']:.4f}")
        print(f"Source: {metadata['source']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Section: {metadata['section_title']}")
        print(f"Content: {result['content'][:300]}")


if __name__ == "__main__":
    main()
