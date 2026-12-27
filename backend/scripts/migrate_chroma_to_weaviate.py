
import uuid

import chromadb
import weaviate
from dotenv import load_dotenv
from weaviate.classes.config import Configure, DataType, Property
from weaviate.classes.data import DataObject
from weaviate.classes.init import Auth

from app.core.config import config
import os


load_dotenv()

WEAVIATE_URL = os.getenv("WEAVIATE_URL")
WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

COLLECTION_NAME = "FinBaseKnowledge"
NAMESPACE = uuid.NAMESPACE_URL


def main():
    if not WEAVIATE_URL or not WEAVIATE_API_KEY:
        raise ValueError("Missing Weaviate credentials in .env")

    # Connect to existing local Chroma database.
    chroma_client = chromadb.PersistentClient(
        path=config.CHROMA["PERSIST_DIRECTORY"]
    )
    chroma_collection = chroma_client.get_collection(
        name=config.CHROMA["COLLECTION_NAME"]
    )

    total = chroma_collection.count()
    print(f"Chroma documents found: {total}")

    if total == 0:
        raise RuntimeError("Chroma collection is empty.")

    # Fetch all existing records and embeddings.
    records = chroma_collection.get(
        include=["documents", "metadatas", "embeddings"]
    )

    if not records["ids"]:
        raise RuntimeError("No records returned from Chroma.")

    if records["embeddings"] is None:
        raise RuntimeError("Chroma embeddings are missing.")

    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=WEAVIATE_URL,
        auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
    )

    try:
        if not client.is_ready():
            raise RuntimeError("Weaviate is not ready.")

        if not client.collections.exists(COLLECTION_NAME):
            collection = client.collections.create(
                name=COLLECTION_NAME,
                vector_config=Configure.Vectors.self_provided(),
                properties=[
                    Property(name="content", data_type=DataType.TEXT),
                    Property(name="source", data_type=DataType.TEXT),
                    Property(name="domain", data_type=DataType.TEXT),
                    Property(name="page_number", data_type=DataType.INT),
                    Property(name="section_number", data_type=DataType.INT),
                    Property(name="section_title", data_type=DataType.TEXT),
                    Property(name="chunk_index", data_type=DataType.INT),
                    Property(name="original_id", data_type=DataType.TEXT),
                ],
            )
        else:
            collection = client.collections.get(COLLECTION_NAME)

        existing_count = collection.aggregate.over_all(
            total_count=True
        ).total_count

        if existing_count > 0:
            raise RuntimeError(
                f"Weaviate collection already contains "
                f"{existing_count} objects. Aborting to avoid duplicates."
            )

        print("Uploading documents to Weaviate...")

        with collection.batch.fixed_size(batch_size=50) as batch:
            for i, chunk_id in enumerate(records["ids"]):
                metadata = records["metadatas"][i] or {}
                content = records["documents"][i]
                vector = records["embeddings"][i].tolist()

                if len(vector) != 384:
                    raise ValueError(
                        f"Unexpected embedding dimension for {chunk_id}: "
                        f"{len(vector)}"
                    )

                properties = {
                    "content": content,
                    "source": metadata.get("source", ""),
                    "domain": metadata.get("domain", ""),
                    "page_number": int(metadata.get("page_number", 0)),
                    "section_number": int(metadata.get("section_number", 0)),
                    "section_title": metadata.get("section_title", ""),
                    "chunk_index": int(metadata.get("chunk_index", 0)),
                    "original_id": chunk_id,
                }

                object_uuid = uuid.uuid5(
                    NAMESPACE,
                    f"finbase:{chunk_id}",
                )

                batch.add_object(
                    properties=properties,
                    vector=vector,
                    uuid=object_uuid,
                )

        failed = collection.batch.failed_objects

        if failed:
            print(f"Failed objects: {len(failed)}")
            for item in failed[:5]:
                print(item.message)
            raise RuntimeError("Migration completed with errors.")

        final_count = collection.aggregate.over_all(
            total_count=True
        ).total_count

        print(f"Migration finished: {final_count}/{total} documents")

        if final_count != total:
            raise RuntimeError("Document count mismatch!")

    finally:
        client.close()


if __name__ == "__main__":
    main()
