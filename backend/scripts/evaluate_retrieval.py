
import csv
from datetime import datetime
from pathlib import Path

from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever


TOP_K = 5

# Each paraphrase tests the same underlying information need
# using different wording.
TEST_QUERIES = [
    # Fixed Deposits
    {
        "id": "FD-01",
        "domain": "fixed_deposits",
        "query": "What interest benefit do elderly customers get on FDs?",
    },
    {
        "id": "FD-01-P1",
        "domain": "fixed_deposits",
        "query": "Do senior citizens receive an additional interest rate on fixed deposits?",
    },
    {
        "id": "FD-01-P2",
        "domain": "fixed_deposits",
        "query": "Is there a higher FD interest rate for older customers?",
    },
    {
        "id": "FD-02",
        "domain": "fixed_deposits",
        "query": "Can I close my fixed deposit before maturity?",
    },
    {
        "id": "FD-02-P1",
        "domain": "fixed_deposits",
        "query": "What happens if I withdraw my FD before its maturity date?",
    },
    {
        "id": "FD-02-P2",
        "domain": "fixed_deposits",
        "query": "Are premature withdrawals of fixed deposits allowed?",
    },
    {
        "id": "FD-03",
        "domain": "fixed_deposits",
        "query": "What are the available FD investment periods?",
    },
    {
        "id": "FD-03-P1",
        "domain": "fixed_deposits",
        "query": "What tenure options are available when opening a fixed deposit?",
    },
    {
        "id": "FD-03-P2",
        "domain": "fixed_deposits",
        "query": "For how long can I invest my money in an FD?",
    },

    # Payments and UPI
    {
        "id": "PAY-01",
        "domain": "payments",
        "query": "My UPI payment failed but my bank account was debited. What happens now?",
    },
    {
        "id": "PAY-01-P1",
        "domain": "payments",
        "query": "Money was deducted from my account even though the UPI transaction failed. What should I do?",
    },
    {
        "id": "PAY-01-P2",
        "domain": "payments",
        "query": "I haven't received confirmation for my UPI payment, but the amount has been debited.",
    },
    {
        "id": "PAY-02",
        "domain": "payments",
        "query": "How long does a failed UPI transaction refund take?",
    },
    {
        "id": "PAY-02-P1",
        "domain": "payments",
        "query": "When will the money from my failed UPI payment be credited back?",
    },
    {
        "id": "PAY-02-P2",
        "domain": "payments",
        "query": "What is the refund timeline for an unsuccessful UPI transfer?",
    },
    {
        "id": "PAY-03",
        "domain": "payments",
        "query": "Can I get compensation if my UPI refund is delayed?",
    },
    {
        "id": "PAY-03-P1",
        "domain": "payments",
        "query": "Am I eligible for compensation when a failed UPI transaction is not refunded on time?",
    },
    {
        "id": "PAY-03-P2",
        "domain": "payments",
        "query": "Is there a penalty payable to customers for delayed UPI refunds?",
    },

    # Credit Cards
    {
        "id": "CC-01",
        "domain": "credit_cards",
        "query": "How much should I pay to avoid late payment issues?",
    },
    {
        "id": "CC-01-P1",
        "domain": "credit_cards",
        "query": "Do I need to pay the full outstanding balance or just the minimum due?",
    },
    {
        "id": "CC-01-P2",
        "domain": "credit_cards",
        "query": "What payment amount should I clear before the due date?",
    },
    {
        "id": "CC-02",
        "domain": "credit_cards",
        "query": "When does the interest-free period apply?",
    },
    {
        "id": "CC-02-P1",
        "domain": "credit_cards",
        "query": "Under what conditions can I avoid interest on credit card purchases?",
    },
    {
        "id": "CC-02-P2",
        "domain": "credit_cards",
        "query": "How does the credit card interest-free billing period work?",
    },
    {
        "id": "CC-03",
        "domain": "credit_cards",
        "query": "What happens if I pay only the minimum amount?",
    },
    {
        "id": "CC-03-P1",
        "domain": "credit_cards",
        "query": "What are the consequences of paying only the minimum amount due on my card?",
    },
    {
        "id": "CC-03-P2",
        "domain": "credit_cards",
        "query": "Will I be charged interest if I pay the minimum due instead of the full bill?",
    },

    # Savings Accounts
    {
        "id": "SAV-01",
        "domain": "savings_accounts",
        "query": "How do I open an account without visiting a branch?",
    },
    {
        "id": "SAV-01-P1",
        "domain": "savings_accounts",
        "query": "Can I open a savings account completely online?",
    },
    {
        "id": "SAV-01-P2",
        "domain": "savings_accounts",
        "query": "What is the process for opening a digital savings account from home?",
    },
    {
        "id": "SAV-02",
        "domain": "savings_accounts",
        "query": "Is there a minimum balance requirement?",
    },
    {
        "id": "SAV-02-P1",
        "domain": "savings_accounts",
        "query": "Do I need to maintain a minimum amount in my savings account?",
    },
    {
        "id": "SAV-02-P2",
        "domain": "savings_accounts",
        "query": "What is the minimum balance I must keep in the account?",
    },
    {
        "id": "SAV-03",
        "domain": "savings_accounts",
        "query": "Can I get a virtual debit card immediately?",
    },
    {
        "id": "SAV-03-P1",
        "domain": "savings_accounts",
        "query": "Is a digital debit card issued when I open an online savings account?",
    },
    {
        "id": "SAV-03-P2",
        "domain": "savings_accounts",
        "query": "How soon can I access my virtual card after account opening?",
    },

    # Personal Loans
    {
        "id": "LOAN-01",
        "domain": "personal_loans",
        "query": "What salary do I need to qualify for a personal loan?",
    },
    {
        "id": "LOAN-01-P1",
        "domain": "personal_loans",
        "query": "Is there a minimum monthly income requirement for a personal loan?",
    },
    {
        "id": "LOAN-01-P2",
        "domain": "personal_loans",
        "query": "How much should I earn to be eligible for a personal loan?",
    },
    {
        "id": "LOAN-02",
        "domain": "personal_loans",
        "query": "What is the minimum CIBIL score?",
    },
    {
        "id": "LOAN-02-P1",
        "domain": "personal_loans",
        "query": "What credit score is required to apply for a personal loan?",
    },
    {
        "id": "LOAN-02-P2",
        "domain": "personal_loans",
        "query": "Is there a minimum credit score for loan approval?",
    },
    {
        "id": "LOAN-03",
        "domain": "personal_loans",
        "query": "What is the maximum loan amount I can get?",
    },
    {
        "id": "LOAN-03-P1",
        "domain": "personal_loans",
        "query": "What is the highest personal loan amount offered?",
    },
    {
        "id": "LOAN-03-P2",
        "domain": "personal_loans",
        "query": "What is the upper limit for a personal loan?",
    },

    # KYC and Security
    {
        "id": "KYC-01",
        "domain": "kyc_security",
        "query": "Can I complete KYC with just Aadhaar?",
    },
    {
        "id": "KYC-01-P1",
        "domain": "kyc_security",
        "query": "Is Aadhaar alone sufficient for completing customer verification?",
    },
    {
        "id": "KYC-01-P2",
        "domain": "kyc_security",
        "query": "Can I finish the KYC process without submitting any other identity document besides Aadhaar?",
    },
    {
        "id": "KYC-02",
        "domain": "kyc_security",
        "query": "Which identity documents are accepted?",
    },
    {
        "id": "KYC-02-P1",
        "domain": "kyc_security",
        "query": "What documents can I submit as proof of identity?",
    },
    {
        "id": "KYC-02-P2",
        "domain": "kyc_security",
        "query": "Which valid ID proofs are accepted for verification?",
    },
    {
        "id": "KYC-03",
        "domain": "kyc_security",
        "query": "Do I need my original PAN card for Video KYC?",
    },
    {
        "id": "KYC-03-P1",
        "domain": "kyc_security",
        "query": "Is the physical PAN card required during video verification?",
    },
    {
        "id": "KYC-03-P2",
        "domain": "kyc_security",
        "query": "Can I complete Video KYC without carrying my original PAN card?",
    },
]


def get_field(result, *keys, default=""):
    """Read a field from either a flat result or its metadata."""
    metadata = result.get("metadata", {})

    for key in keys:
        if key in result and result[key] is not None:
            return result[key]

        if isinstance(metadata, dict):
            if key in metadata and metadata[key] is not None:
                return metadata[key]

    return default


def export_results(rows):
    # Script runs from backend; save results in project-root evaluation/results.
    output_dir = Path("../evaluation/results")
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"retrieval_comparison_{timestamp}.csv"

    fieldnames = [
        "query_id",
        "query",
        "expected_domain",
        "retrieval_mode",
        "rank",
        "chunk_id",
        "source",
        "domain",
        "page_number",
        "section_number",
        "section_title",
        "distance",
        "bm25_score",
        "rrf_score",
        "dense_rank",
        "bm25_rank",
        "retrieval_sources",
        "content",
    ]

    with output_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return output_file


def run_evaluation():
    print("Initializing retrieval components...")

    embedding_model = EmbeddingModel()
    vector_store = VectorStore()

    dense_retriever = Retriever(embedding_model, vector_store)
    bm25_retriever = BM25Retriever(vector_store)
    hybrid_retriever = HybridRetriever(
        dense_retriever=dense_retriever,
        bm25_retriever=bm25_retriever,
        rrf_k=60,
        candidate_k=15,
    )

    print(f"Knowledge base chunks: {vector_store.get_collection_count()}")
    print(f"Test queries: {len(TEST_QUERIES)}")
    print(
        "Retrieval modes: "
        "dense_filtered, dense_unfiltered, bm25_filtered, hybrid_filtered"
    )
    print(f"Top K: {TOP_K}\n")

    rows = []

    for index, test in enumerate(TEST_QUERIES, start=1):
        print("=" * 90)
        print(f"[{index}/{len(TEST_QUERIES)}] {test['id']}")
        print(f"Query: {test['query']}")
        print(f"Expected domain: {test['domain']}")

        modes = [
            (
                "dense_filtered",
                dense_retriever,
                test["domain"],
            ),
            (
                "dense_unfiltered",
                dense_retriever,
                None,
            ),
            (
                "bm25_filtered",
                bm25_retriever,
                test["domain"],
            ),
            (
                "hybrid_filtered",
                hybrid_retriever,
                test["domain"],
            ),
        ]

        for mode_name, active_retriever, domain_filter in modes:
            results = active_retriever.retrieve(
                query=test["query"],
                top_k=TOP_K,
                domain=domain_filter,
            )

            print(f"\n  {mode_name.upper()}")

            if not results:
                print("    No results returned.")
                continue

            for rank, result in enumerate(results, start=1):
                chunk_id = get_field(result, "chunk_id", "id")
                source = get_field(result, "source")
                domain = get_field(result, "domain")
                page = get_field(result, "page_number")
                section = get_field(result, "section_number")
                title = get_field(result, "section_title")
                content = get_field(result, "content", "document")

                distance = result.get("distance", "")
                bm25_score = result.get("bm25_score", "")

                rrf_score = result.get("rrf_score", "")
                dense_rank = result.get("dense_rank", "")
                bm25_rank = result.get("bm25_rank", "")
                retrieval_sources = result.get("retrieval_sources", [])

                if mode_name.startswith("dense"):
                    score_label = f"Cosine distance: {distance}"
                elif mode_name == "bm25_filtered":
                    score_label = (
                        f"BM25 score: {bm25_score:.4f}"
                        if isinstance(bm25_score, (int, float))
                        else f"BM25 score: {bm25_score}"
                    )
                else:
                    score_label = (
                        f"RRF: {rrf_score:.6f} | "
                        f"Dense rank: {dense_rank} | BM25 rank: {bm25_rank}"
                    )

                print(
                    f"    Rank {rank} | {score_label} | "
                    f"{source} | Page: {page} | Section: {section}"
                )

                rows.append({
                    "query_id": test["id"],
                    "query": test["query"],
                    "expected_domain": test["domain"],
                    "retrieval_mode": mode_name,
                    "rank": rank,
                    "chunk_id": chunk_id,
                    "source": source,
                    "domain": domain,
                    "page_number": page,
                    "section_number": section,
                    "section_title": title,
                    "distance": distance,
                    "bm25_score": bm25_score,
                    "rrf_score": rrf_score,
                    "dense_rank": dense_rank,
                    "bm25_rank": bm25_rank,
                    "retrieval_sources": ",".join(retrieval_sources),
                    "content": content,
                })

    output_file = export_results(rows)

    print("\n" + "=" * 90)
    print("RETRIEVAL COMPARISON COMPLETED")
    print(f"Queries evaluated: {len(TEST_QUERIES)}")
    print(f"Retrieval runs: {len(TEST_QUERIES) * 4}")
    print(f"Result rows exported: {len(rows)}")
    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    run_evaluation()
