
from pathlib import Path

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages
from app.ingestion.chunker import chunk_segments
from app.retrieval.embeddings import EmbeddingModel


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"


# 1. Generate document chunks.
pages = load_documents(PDF_DIR)
segments = preprocess_pages(pages)
chunks = chunk_segments(segments)

print(f"\nTotal chunks: {len(chunks)}")


# 2. Initialize embedding model.
embedding_model = EmbeddingModel()

print(f"Model: {embedding_model.MODEL_NAME}")
print(f"Embedding dimension: {embedding_model.dimension}")

assert embedding_model.dimension == 384


# 3. Generate embeddings for a small sample first.
sample_chunks = chunks[:5]

sample_embeddings = embedding_model.embed_documents(sample_chunks)

print(f"\nSample embeddings generated: {len(sample_embeddings)}")

assert len(sample_embeddings) == len(sample_chunks)
assert all(len(vector) == 384 for vector in sample_embeddings)


# 4. Test query embedding.
query = "What additional interest rate do senior citizens receive on fixed deposits?"

query_embedding = embedding_model.embed_query(query)

print(f"Query embedding dimension: {len(query_embedding)}")

assert len(query_embedding) == 384


# 5. Validate normalization.
for vector in sample_embeddings + [query_embedding]:
    magnitude = sum(value ** 2 for value in vector) ** 0.5
    assert abs(magnitude - 1.0) < 1e-5

print("\nAll embedding validations passed.")
