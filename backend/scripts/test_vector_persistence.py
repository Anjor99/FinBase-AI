import chromadb

from app.core.config import config


# Create a completely new client.
client = chromadb.PersistentClient(
    path=config.CHROMA["PERSIST_DIRECTORY"]
)

# Load the existing collection.
collection = client.get_collection(
    name=config.CHROMA["COLLECTION_NAME"]
)

# Retrieve one stored record.
result = collection.get(
    limit=1,
    include=["documents", "metadatas", "embeddings"],
)

# Validate persistence.
assert collection.count() == 826
assert len(result["ids"]) == 1
assert result["documents"][0]
assert result["metadatas"][0]["source"]
assert len(result["embeddings"][0]) == 384

print("Collection count:", collection.count())
print("Sample ID:", result["ids"][0])
print("Sample metadata:", result["metadatas"][0])
print("Stored document:", result["documents"][0][:150])
print("Embedding dimension:", len(result["embeddings"][0]))

print("\nPersistence validation passed.")