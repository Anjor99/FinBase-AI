
import os

import weaviate
from dotenv import load_dotenv
from weaviate.classes.init import Auth

load_dotenv()

url = os.getenv("WEAVIATE_URL")
api_key = os.getenv("WEAVIATE_API_KEY")

if not url or not api_key:
    raise ValueError("Missing WEAVIATE_URL or WEAVIATE_API_KEY in .env")

client = None

try:
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=url,
        auth_credentials=Auth.api_key(api_key),
    )

    print("Connected:", client.is_ready())
    print("Collections:", client.collections.list_all())

except Exception as exc:
    print(f"Connection failed: {exc}")
    raise

finally:
    if client:
        client.close()
