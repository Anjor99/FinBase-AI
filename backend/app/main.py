
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import config
from app.generation.answer_generator import AnswerGenerator
from app.llm.groq_client import GroqClient
from app.retrieval.embeddings import EmbeddingModel
from app.retrieval.vector_store import VectorStore
from app.retrieval.retriever import Retriever
from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.routes.chat import router as chat_router
from app.routes.documents import router as documents_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    groq_client = None
    vector_store = None

    app.state.answer_generator = None
    app.state.groq_client = None

    try:
        print("Initializing FinBase-AI services...")

        # Initialize embeddings and Weaviate vector store
        embedding_model = EmbeddingModel()
        vector_store = VectorStore()

        collection_count = vector_store.get_collection_count()

        if collection_count == 0:
            raise RuntimeError("Weaviate collection is empty.")

        # Initialize retrieval pipeline
        dense_retriever = Retriever(
            embedding_model=embedding_model,
            vector_store=vector_store,
        )

        bm25_retriever = BM25Retriever(
            vector_store=vector_store,
        )

        hybrid_retriever = HybridRetriever(
            dense_retriever=dense_retriever,
            bm25_retriever=bm25_retriever,
            rrf_k=60,
            candidate_k=15,
        )

        # Initialize LLM client
        groq_client = GroqClient()

        answer_generator = AnswerGenerator(
            retriever=hybrid_retriever,
            llm_client=groq_client,
            top_k=5,
        )

        app.state.answer_generator = answer_generator
        app.state.groq_client = groq_client

        print(f"FinBase-AI ready. Indexed chunks: {collection_count}")
        print(f"Vector database: Weaviate")
        print(f"LLM model: {groq_client.model}")

        yield

    finally:
        if groq_client is not None:
            await groq_client.close()

        if vector_store is not None:
            vector_store.close()

        app.state.answer_generator = None
        app.state.groq_client = None

        print("FinBase-AI services shut down.")


app = FastAPI(
    title="FinBase AI",
    description="AI-powered FinTech Customer Support Assistant",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(chat_router)
app.include_router(documents_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to FinBase AI API",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
