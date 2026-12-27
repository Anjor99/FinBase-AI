from pathlib import Path

from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_pages
from app.ingestion.chunker import chunk_segments
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore


def main():
    raw_dir = Path("data/raw")

    # 1. Load PDFs
    pages = load_documents(raw_dir)

    # 2. Extract section-aware segments
    segments = preprocess_pages(pages)

    # 3. Create FAQ-aware and policy chunks
    chunks = chunk_segments(segments)

    # 4. Generate embeddings
    embedding_model = EmbeddingModel()
    embeddings = embedding_model.embed_documents(chunks)

    # 5. Rebuild ChromaDB collection
    vector_store = VectorStore()
    vector_store.reset_collection()

    # 6. Store chunks and embeddings
    vector_store.add_documents(chunks, embeddings)

    print("\nKnowledge base ingestion completed.")
    print(f"Pages processed: {len(pages)}")
    print(f"Segments processed: {len(segments)}")
    print(f"Chunks generated: {len(chunks)}")
    print(f"Indexed chunks: {vector_store.get_collection_count()}")


if __name__ == "__main__":
    main()