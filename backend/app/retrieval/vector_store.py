
import uuid

import weaviate
from weaviate.classes.init import Auth

from app.core.config import config
from app.ingestion.chunker import DocumentChunk


class VectorStore:
    """Managed vector storage using Weaviate Cloud."""

    NAMESPACE = uuid.NAMESPACE_URL

    def __init__(self):
        url = config.WEAVIATE["URL"]
        api_key = config.WEAVIATE["API_KEY"]

        if not url or not api_key:
            raise ValueError("Missing Weaviate credentials.")

        self.client = weaviate.connect_to_weaviate_cloud(
            cluster_url=url,
            auth_credentials=Auth.api_key(api_key),
        )

        if not self.client.is_ready():
            self.client.close()
            raise RuntimeError("Weaviate is not ready.")

        collection_name = config.WEAVIATE["COLLECTION_NAME"]

        if not self.client.collections.exists(collection_name):
            self.client.close()
            raise RuntimeError(
                f"Weaviate collection '{collection_name}' does not exist."
            )

        self.collection = self.client.collections.get(collection_name)

    def add_documents(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        """Insert or update chunks with their supplied embeddings."""

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must match.")

        with self.collection.batch.fixed_size(batch_size=50) as batch:
            for chunk, embedding in zip(chunks, embeddings):
                chunk_id = (
                    f"{chunk.source}:"
                    f"{chunk.page_number}:"
                    f"{chunk.section_number}:"
                    f"{chunk.chunk_index}"
                )

                object_uuid = uuid.uuid5(
                    self.NAMESPACE,
                    f"finbase:{chunk_id}",
                )

                batch.add_object(
                    uuid=object_uuid,
                    vector=embedding,
                    properties={
                        "content": chunk.content,
                        "source": chunk.source,
                        "domain": chunk.domain,
                        "page_number": int(chunk.page_number),
                        "section_number": int(chunk.section_number),
                        "section_title": chunk.section_title or "",
                        "chunk_index": int(chunk.chunk_index),
                        "original_id": chunk_id,
                    },
                )

        if self.collection.batch.failed_objects:
            raise RuntimeError("Some Weaviate batch writes failed.")

    def get_collection_count(self) -> int:
        return self.collection.aggregate.over_all(
            total_count=True
        ).total_count

    def get_collection_info(self) -> dict:
        return {
            "name": config.WEAVIATE["COLLECTION_NAME"],
            "count": self.get_collection_count(),
        }

    def get_all_documents(self) -> list[dict]:
        """Fetch all text records for the local BM25 index."""

        results = self.collection.query.fetch_objects(
            limit=1000,
            include_vector=False,
        )

        return [
            {
                "id": obj.properties["original_id"],
                "content": obj.properties["content"],
                "metadata": {
                    "source": obj.properties["source"],
                    "domain": obj.properties["domain"],
                    "page_number": obj.properties["page_number"],
                    "section_number": obj.properties["section_number"],
                    "section_title": obj.properties["section_title"],
                    "chunk_index": obj.properties["chunk_index"],
                },
            }
            for obj in results.objects
        ]

    def close(self):
        if self.client:
            self.client.close()
