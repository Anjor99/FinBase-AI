
import chromadb

from app.core.config import config
from app.ingestion.chunker import DocumentChunk


class VectorStore:
    """
    Persistent vector storage using ChromaDB.
    """

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=config.CHROMA["PERSIST_DIRECTORY"]
        )

        self.collection = self.client.get_or_create_collection(
            name=config.CHROMA["COLLECTION_NAME"],
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        """
        Store document chunks, embeddings and metadata.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match"
            )

        if not chunks:
            return

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            chunk_id = (
                f"{chunk.source}:"
                f"{chunk.page_number}:"
                f"{chunk.section_number}:"
                f"{chunk.chunk_index}"
            )

            ids.append(chunk_id)
            documents.append(chunk.content)

            metadatas.append({
                "source": chunk.source,
                "domain": chunk.domain,
                "page_number": chunk.page_number,
                "section_number": chunk.section_number,
                "section_title": chunk.section_title,
                "chunk_index": chunk.chunk_index,
            })

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def get_collection_count(self) -> int:
        """Return the number of stored chunks."""
        return self.collection.count()

    def get_collection_info(self) -> dict:
        """Return basic collection information."""
        return {
            "name": self.collection.name,
            "count": self.collection.count(),
            "metadata": self.collection.metadata,
        }

import chromadb

from app.core.config import config
from app.ingestion.chunker import DocumentChunk


class VectorStore:
    """
    Persistent vector storage using ChromaDB.
    """

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=config.CHROMA["PERSIST_DIRECTORY"]
        )

        self.collection = self.client.get_or_create_collection(
            name=config.CHROMA["COLLECTION_NAME"],
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        """
        Store document chunks, embeddings and metadata.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match"
            )

        if not chunks:
            return

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            chunk_id = (
                f"{chunk.source}:"
                f"{chunk.page_number}:"
                f"{chunk.section_number}:"
                f"{chunk.chunk_index}"
            )

            ids.append(chunk_id)
            documents.append(chunk.content)

            metadatas.append({
                "source": chunk.source,
                "domain": chunk.domain,
                "page_number": chunk.page_number,
                "section_number": chunk.section_number,
                "section_title": chunk.section_title,
                "chunk_index": chunk.chunk_index,
            })

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def get_collection_count(self) -> int:
        """Return the number of stored chunks."""
        return self.collection.count()

    def get_collection_info(self) -> dict:
        """Return basic collection information."""
        return {
            "name": self.collection.name,
            "count": self.collection.count(),
            "metadata": self.collection.metadata,
        }
        
    def reset_collection(self) -> None:
        self.client.delete_collection(
            name=config.CHROMA["COLLECTION_NAME"]
        )

        self.collection = self.client.get_or_create_collection(
            name=config.CHROMA["COLLECTION_NAME"],
            metadata={"hnsw:space": "cosine"},
        )
