
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever


# Initialize components.
embedding_model = EmbeddingModel()
vector_store = VectorStore()

retriever = Retriever(
    embedding_model=embedding_model,
    vector_store=vector_store,
)


# One representative question per FinBase domain.
test_questions = [
    {
        "domain": "fixed_deposits",
        "question": "What are the fixed deposit tenures and what additional interest do senior citizens receive?",
    },
    {
        "domain": "payments",
        "question": "How are UPI transaction failures and refund settlements handled?",
    },
    {
        "domain": "credit_cards",
        "question": "What are the credit card billing, payment due date and late payment rules?",
    },
    {
        "domain": "savings_accounts",
        "question": "What are the requirements and procedures for opening a digital savings account?",
    },
    {
        "domain": "personal_loans",
        "question": "What are the eligibility requirements for applying for a personal loan?",
    },
    {
        "domain": "kyc_security",
        "question": "What documents are required for KYC verification and how is customer identity verified?",
    },
]


print("\n========== FINBASE RETRIEVAL TEST ==========")

for test_case in test_questions:
    expected_domain = test_case["domain"]
    question = test_case["question"]

    print("\n" + "=" * 70)
    print(f"Expected domain: {expected_domain}")
    print(f"Question: {question}")
    print("-" * 70)

    results = retriever.retrieve(
        query=question,
        top_k=5,
        domain=expected_domain,
    )

    if not results:
        print("No results returned.")
        continue

    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nRank: {rank}")
        print(f"Source: {metadata['source']}")
        print(f"Domain: {metadata['domain']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Section: {metadata['section_title']}")
        print(f"Cosine distance: {result['distance']:.4f}")
        print(f"Content: {result['content'][:800]}")

        if metadata["domain"] == expected_domain:
            print("Domain match: YES")
        else:
            print("Domain match: NO")


print("\n========== RETRIEVAL TEST COMPLETED ==========")
