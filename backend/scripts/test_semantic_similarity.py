
from app.retrieval.embeddings import EmbeddingModel


embedding_model = EmbeddingModel()


# Semantically related questions.
related_questions = [
    "What additional interest rate do senior citizens receive on fixed deposits?",
    "How much extra FD interest is offered to customers aged 60 and above?",
]

# Semantically unrelated questions.
unrelated_question = (
    "What documents are required for KYC verification?"
)


# Generate embeddings.
related_embeddings = embedding_model.model.encode(
    related_questions,
    normalize_embeddings=True,
)

unrelated_embedding = embedding_model.embed_query(
    unrelated_question
)


# Calculate cosine similarity.
# Since vectors are normalized, their dot product equals cosine similarity.
related_similarity = float(
    related_embeddings[0] @ related_embeddings[1]
)

unrelated_similarity = float(
    related_embeddings[0] @ unrelated_embedding
)


# Display results.
print("\n========== SEMANTIC SIMILARITY TEST ==========")

print(f"Related question similarity:   {related_similarity:.4f}")
print(f"Unrelated question similarity: {unrelated_similarity:.4f}")

print("\nRelated questions:")
for question in related_questions:
    print(f"- {question}")

print(f"\nUnrelated question:\n- {unrelated_question}")


# Validate relative similarity.
assert related_similarity > unrelated_similarity, (
    "Related questions should have higher similarity than unrelated questions."
)

print("\nSemantic similarity validation passed.")
