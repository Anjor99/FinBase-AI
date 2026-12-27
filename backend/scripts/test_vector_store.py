
from pathlib import Path

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages
from app.ingestion.chunker import chunk_segments
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore


BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "raw"


# 1. Prepare document chunks.
pages = load_documents(PDF_DIR)
segments = preprocess_pages(pages)
chunks = chunk_segments(segments)

print(f"\nTotal chunks: {len(chunks)}")


# 2. Generate embeddings.
embedding_model = EmbeddingModel()
embeddings = embedding_model.embed_documents(chunks)

print(f"Generated embeddings: {len(embeddings)}")


# 3. Initialize ChromaDB.
vector_store = VectorStore()

print("\nBefore insertion:")
print(vector_store.get_collection_info())


# 4. Insert documents.
vector_store.add_documents(chunks, embeddings)

print("\nAfter insertion:")
print(vector_store.get_collection_info())


# 5. Validate insertion.
assert vector_store.get_collection_count() == len(chunks)

print("\nVector store validation passed.")
