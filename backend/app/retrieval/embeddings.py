
from sentence_transformers import SentenceTransformer

from app.ingestion.chunker import DocumentChunk
from app.core.config import config


class EmbeddingModel:
    """
    Generates vector embeddings using Sentence Transformers.
    """

    def __init__(self):
        self.MODEL_NAME = config.EMBEDDING_MODEL_NAME
        self.model = SentenceTransformer(
            config.EMBEDDING_MODEL_NAME,
            local_files_only=False,
        )
        self.dimension = self.model.get_embedding_dimension()

    def embed_documents(self, chunks: list[DocumentChunk]) -> list[list[float]]:
        """
        Generate embeddings for document chunks.

        Returns one 384-dimensional vector per chunk.
        """
        if not chunks:
            return []

        texts = [chunk.content for chunk in chunks]

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True,
        )

        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        """
        Generate an embedding for a customer query.
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        embedding = self.model.encode(
            query.strip(),
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        return embedding.tolist()
