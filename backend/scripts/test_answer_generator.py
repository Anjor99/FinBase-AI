
import argparse
import asyncio
import sys
from pathlib import Path

# Ensure imports work when this script is run as a module from backend.
from app.core.config import config
from app.generation.answer_generator import AnswerGenerator
from app.llm.groq_client import GroqClient
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever


async def main(question: str, domain: str | None) -> None:
    groq_client = None

    try:
        print("\n=== FinBase-AI Integration Test ===\n")

        # 1. Initialize existing retrieval components.
        print("[1/5] Loading embedding model...")
        embedding_model = EmbeddingModel()

        print("[2/5] Connecting to ChromaDB...")
        vector_store = VectorStore()

        collection_count = vector_store.get_collection_count()
        print(f"      Indexed chunks: {collection_count}")

        if collection_count == 0:
            raise RuntimeError("ChromaDB collection is empty.")

        # 2. Initialize dense and BM25 retrievers.
        print("[3/5] Initializing hybrid retrieval...")

        dense_retriever = Retriever(
            embedding_model=embedding_model,
            vector_store=vector_store,
        )

        bm25_retriever = BM25Retriever(
            vector_store=vector_store,
        )

        hybrid_retriever = HybridRetriever(
            dense_retriever=dense_retriever,
            bm25_retriever=bm25_retriever,
            rrf_k=60,
            candidate_k=15,
        )

        print("      Strategy: Dense + BM25 + RRF")
        print("      RRF k: 60")
        print("      Candidate k: 15")
        print("      Final top-k: 5")

        # 3. Initialize Groq.
        print("[4/5] Initializing Groq client...")
        groq_client = GroqClient()
        print(f"      Model: {groq_client.model}")

        # 4. Connect retrieval to generation.
        answer_generator = AnswerGenerator(
            retriever=hybrid_retriever,
            llm_client=groq_client,
            top_k=5,
        )

        # 5. Retrieve context and stream the answer.
        print("\n[5/5] Generating grounded answer...")
        print(f"      Question: {question}")
        print(f"      Domain: {domain or 'No domain filter'}")

        sources, token_stream = await answer_generator.stream_answer(
            question=question,
            domain=domain,
        )

        print("\n--- Retrieved Sources ---")

        if not sources:
            print("No relevant chunks retrieved.")
            return

        for source in sources:
            print(
                f"[{source['id']}] "
                f"{source['document']} | "
                f"Page: {source['page']} | "
                f"Section: {source['section'] or 'N/A'}"
            )

        print("\n--- Streamed Answer ---\n")

        token_count = 0

        async for token in token_stream:
            print(token, end="", flush=True)
            token_count += 1

        print("\n\n--- Test Summary ---")
        print(f"Sources supplied to generator: {len(sources)}")
        print(f"Streamed tokens: {token_count}")
        print("Integration test completed.")

    finally:
        if groq_client is not None:
            await groq_client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Test FinBase-AI hybrid retrieval and Groq generation."
    )

    parser.add_argument(
        "--question",
        default="What are the requirements for opening a savings account?",
        help="Question to ask the policy assistant.",
    )

    parser.add_argument(
        "--domain",
        default="savings_accounts",
        help="Optional document domain filter.",
    )

    args = parser.parse_args()

    asyncio.run(main(args.question, args.domain))
