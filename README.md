# FinBase AI --- FinTech Customer Support Assistant

FinBase AI is a document-grounded customer support assistant for a
fictional financial services platform. It uses Retrieval-Augmented
Generation (RAG) to answer natural-language questions using a curated
collection of financial policy and operational documents, with source
references.

> **Project status:** FinBase AI is fully deployed. The FastAPI backend
> runs on AWS EC2, the public API is routed through Cloudflare Tunnel,
> and the React + Vite frontend is live on Vercel. The production
> frontend is available at [finbase-ai.vercel.app](https://finbase-ai.vercel.app/).

## Table of Contents

-   [Overview](#overview)
-   [Features](#features)
-   [Architecture](#architecture)
-   [Technology Stack](#technology-stack)
-   [Knowledge Base](#knowledge-base)
-   [Retrieval Pipeline](#retrieval-pipeline)
-   [API](#api)
-   [Project Structure](#project-structure)
-   [Getting Started](#getting-started)
-   [Configuration](#configuration)
-   [Deployment](#deployment)
-   [Validation](#validation)
-   [Responsible AI](#responsible-ai)
-   [Roadmap](#roadmap)
-   [Contributing](#contributing)
-   [License](#license)

## Overview

Financial products and operational policies are often described across
multiple documents. Finding the right information can be time-consuming,
while unsupported answers can create confusion.

FinBase AI lets users ask questions in natural language and receive
answers based on retrieved passages from the knowledge base. Responses
include source metadata so users can trace information back to its
document and page.

The pipeline extracts and preprocesses PDFs, preserves section and page
metadata, creates searchable chunks, generates embeddings, retrieves
relevant content using vector and keyword search, combines rankings, and
sends the retrieved context to an LLM for answer generation.

## Features

-   Document-grounded answers based on the indexed knowledge base.
-   Dense semantic retrieval using Sentence Transformers and Weaviate
    Cloud.
-   BM25 keyword retrieval.
-   Hybrid ranking using Reciprocal Rank Fusion (RRF).
-   Optional domain filtering for queries.
-   Source metadata, including document and page references.
-   Streaming chat responses using Server-Sent Events (SSE).
-   FastAPI backend with a separate React + Vite frontend.
-   Persistent EC2 deployment managed by systemd.

## Architecture

``` mermaid
flowchart TD
    A[Financial policy PDFs] --> B[PDF extraction]
    B --> C[Section-aware preprocessing]
    C --> D[Chunking and metadata]
    D --> E[Sentence Transformer embeddings]
    E --> F[(Weaviate Cloud)]

    U[Customer question] --> API[FastAPI]
    API --> DR[Dense retrieval]
    API --> BR[BM25 keyword retrieval]
    F --> DR
    K[BM25 document index] --> BR
    DR --> RRF[Reciprocal Rank Fusion]
    BR --> RRF
    RRF --> CTX[Retrieved context and sources]
    CTX --> LLM[Groq LLM]
    LLM --> SSE[SSE response]
    SSE --> UI[React + Vite frontend]
```

## Technology Stack

  Component           Technology
  ------------------- ------------------------------------------
  Backend             Python, FastAPI, Uvicorn
  Frontend            React, Vite
  PDF extraction      PyMuPDF
  Embeddings          Sentence Transformers
  Embedding model     `sentence-transformers/all-MiniLM-L6-v2`
  Vector database     Weaviate Cloud
  Keyword retrieval   BM25 (`rank-bm25`)
  Hybrid ranking      Reciprocal Rank Fusion
  LLM provider        Groq
  LLM model           `openai/gpt-oss-120b`
  Configuration       `python-dotenv`
  Backend hosting     AWS EC2
  Public ingress      Cloudflare Tunnel
  Frontend hosting    Vercel

## Knowledge Base

The initial knowledge base contains six PDF documents:

  Source document   Domain
  ----------------- ------------------
  `sample_1.pdf`    Fixed deposits
  `sample_2.pdf`    Payments
  `sample_3.pdf`    Credit cards
  `sample_4.pdf`    Savings accounts
  `sample_5.pdf`    Personal loans
  `sample_6.pdf`    KYC and security

Current dataset and index facts:

-   Source PDFs: 6
-   Extracted pages: 152
-   Preprocessed section segments: 277
-   Existing Weaviate objects: 850
-   Embedding dimensions: 384
-   Weaviate collection: `FinBaseKnowledge`

The ingestion pipeline previously reported 826 generated chunks. The
deployed Weaviate collection currently contains 850 objects; these
counts represent different processing/index states.

The deployed API uses the existing Weaviate collection. Starting the
service does not re-ingest or re-embed the documents.

## Retrieval Pipeline

### Dense retrieval

The backend uses `sentence-transformers/all-MiniLM-L6-v2` to encode
queries into 384-dimensional vectors and searches the existing
`FinBaseKnowledge` collection in Weaviate Cloud.

### Keyword retrieval

BM25 provides lexical matching. At application startup, the backend
loads the indexed documents from Weaviate to initialize the BM25
retriever.

### Hybrid ranking

Dense and keyword results are combined using Reciprocal Rank Fusion.
Current hybrid settings:

-   `rrf_k`: `60`
-   `candidate_k`: `15`

### Answer generation

The retrieved context is passed to the configured Groq model,
`openai/gpt-oss-120b`. The API streams answer tokens and source
information to the client.

## API

  ----------------------------------------------------------------------------------
  Method                  Endpoint                           Purpose
  ----------------------- ---------------------------------- -----------------------
  `GET`                   `/`                                API welcome and running
                                                             status

  `GET`                   `/health`                          Health check

  `POST`                  `/api/chat`                        Ask a question and
                                                             receive a streamed
                                                             answer

  `GET`                   `/api/documents/{document_name}`   Retrieve
                                                             document-related
                                                             information
  ----------------------------------------------------------------------------------

### Chat request

`POST /api/chat`

``` json
{
  "question": "What is a fixed deposit, and how does it work?",
  "domain": "fixed_deposits"
}
```

-   `question`: required string, 1--2000 characters.
-   `domain`: optional domain filter. Omit it or pass `null` to search
    without a domain restriction.

The endpoint returns `text/event-stream` (Server-Sent Events). The
stream includes source information, generated tokens, and a completion
event.

### Local health check

``` bash
curl http://127.0.0.1:8003/health
```

Expected response:

``` json
{"status":"healthy"}
```

## Project Structure

``` text
FinBase-AI/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   ├── generation/
│   │   ├── api/
│   │   └── main.py
│   ├── data/
│   │   ├── raw/
│   │   └── processed/
│   ├── scripts/
│   ├── storage/
│   ├── requirements.txt
│   └── .env                 # local secrets; not committed
├── frontend/
├── evaluation/
├── docs/
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

-   Python 3.12 recommended for the deployed backend environment
-   Node.js and npm for the frontend
-   Git
-   Groq API key
-   Weaviate Cloud cluster URL and API key

### 1. Clone the repository

``` bash
git clone https://github.com/Anjor99/FinBase-AI.git
cd FinBase-AI
```

### 2. Set up the backend

``` bash
cd backend
python -m venv .venv
```

Activate the environment.

**Linux / macOS**

``` bash
source .venv/bin/activate
```

**Windows PowerShell**

``` powershell
.venv\\Scripts\\Activate.ps1
```

Install dependencies:

``` bash
pip install -r requirements.txt
```

> The EC2 deployment uses CPU-only PyTorch. On a CPU-only host, install
> the CPU wheel compatible with your Python version and platform if the
> dependency installation pulls a CUDA-enabled build.

### 3. Configure environment variables

Create `backend/.env` using the variables shown in
[Configuration](#configuration). Do not commit this file.

### 4. Run the backend locally

From `backend/`:

``` bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8003 --workers 1
```

Check the health endpoint:

``` bash
curl http://127.0.0.1:8003/health
```

### 5. Run the frontend

From `frontend/`, install dependencies and start the Vite development
server:

``` bash
npm install
npm run dev
```

Use the scripts defined in `frontend/package.json` if they differ.

## Configuration

Create `backend/.env`:

``` env
LLM_PROVIDER=groq
LLM_MODEL=openai/gpt-oss-120b
LLM_API_KEY=your_groq_api_key

WEAVIATE_URL=your_weaviate_cluster_url
WEAVIATE_API_KEY=your_weaviate_api_key

CORS_ALLOWED_ORIGINS=https://finbase-ai.vercel.app
```

Replace the example values with your credentials. Never commit real
credentials or share them in screenshots, logs, or public repositories.

The backend configuration also defines:

-   Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
-   Weaviate collection: `FinBaseKnowledge`

For the Vite frontend, configure its API base URL in the frontend
environment:

``` env
VITE_API_BASE_URL=https://api.anjorrane.in
```

`VITE_` variables are exposed in browser code. The API base URL is not a
secret. Never put Groq or Weaviate credentials in frontend variables.

If the API hostname changes, update the frontend variable and add the
exact deployed frontend origin to `CORS_ALLOWED_ORIGINS`.

## Deployment

### Backend --- AWS EC2

The backend is deployed on an Ubuntu EC2 instance.

  Setting                 Value
  ----------------------- -----------------------------------------
  Application directory   `/home/ubuntu/finbase-ai/backend`
  Virtual environment     `/home/ubuntu/finbase-ai/backend/.venv`
  Bind address            `127.0.0.1`
  Port                    `8003`
  Uvicorn workers         `1`
  Process manager         `systemd`
  Service name            `finbase-ai`

The systemd service is enabled to start at boot and is configured to
restart on failure.

Useful commands:

``` bash
sudo systemctl status finbase-ai --no-pager
sudo systemctl restart finbase-ai
sudo journalctl -u finbase-ai -f
```

Local health check:

``` bash
curl -sS http://127.0.0.1:8003/health
```

### Public API --- Cloudflare Tunnel

The public API is available at:

``` text
https://api.anjorrane.in
```

Cloudflare Tunnel publishes this hostname to the backend's local origin:

``` text
http://localhost:8003
```

The backend remains bound to `127.0.0.1`; port `8003` is not exposed
directly through the EC2 security group.

### Frontend --- Vercel

The production frontend is deployed on Vercel:

[https://finbase-ai.vercel.app/](https://finbase-ai.vercel.app/)

It uses the public API base URL `https://api.anjorrane.in` through the
Vite environment variable `VITE_API_BASE_URL`. The deployed frontend
and backend are connected for production use.

## Validation

The following checks have been performed during deployment:

  Check                                 Result
  ------------------------------------- ------------------------
  Weaviate Cloud connection             Passed
  `FinBaseKnowledge` collection found   Passed
  Existing collection count             850 objects
  Embedding model load                  Passed
  Embedding output dimension            384
  FastAPI startup                       Passed
  Local `/health` endpoint              HTTP 200
  Local `/` endpoint                    HTTP 200
  Chat endpoint                         HTTP 200, SSE response
  Retrieval and generation test         Passed

The chat test returned source records, streamed generated answer tokens,
and ended with a completion event. The public API route and production
frontend deployment are configured, and the application is live at
[https://finbase-ai.vercel.app/](https://finbase-ai.vercel.app/).

## Responsible AI

FinBase AI is intended to help users find information in the supplied
documents. It is not a bank, financial institution, or independent
financial adviser.

The assistant should:

1.  Base policy-related answers on retrieved knowledge-base content.
2.  Avoid inventing rates, fees, eligibility requirements, timelines, or
    policies.
3.  Provide source references wherever available.
4.  Clearly state when the documents do not contain enough information.
5.  Distinguish documented policy from general explanation.
6.  Avoid presenting assumptions as official FinBase policy.

Users should verify important financial decisions with the relevant
financial institution.

## Roadmap

-   [x] PDF extraction and section-aware preprocessing
-   [x] Metadata-preserving chunking
-   [x] Sentence Transformer embeddings
-   [x] Weaviate Cloud vector storage
-   [x] Dense semantic retrieval
-   [x] BM25 keyword retrieval
-   [x] Hybrid retrieval with reciprocal rank fusion
-   [x] Groq LLM integration
-   [x] FastAPI chat endpoint
-   [x] Streaming responses
-   [x] Source metadata in chat responses
-   [x] EC2 backend service managed by systemd
-   [x] Publish the backend through the Cloudflare public API hostname
-   [x] Deploy the frontend on Vercel and connect it to the production API
-   [ ] Expand automated retrieval and answer-quality evaluation
-   [ ] Add end-to-end tests
-   [ ] Improve observability, latency tracking, and error reporting
-   [ ] Review answer grounding and unsupported-claim handling

## Contributing

This project is under active development.

-   Keep ingestion, retrieval, generation, and API modules separate.
-   Add tests when changing retrieval or answer-generation behavior.
-   Preserve source and page metadata through the pipeline.
-   Do not commit raw datasets, generated local data, credentials,
    `.env` files, or virtual environments.
-   Use clear commit messages.

## License

License information will be added when the project's distribution terms
are finalized.

------------------------------------------------------------------------

**FinBase AI** --- Making financial policy information easier to access
through grounded AI-powered assistance.
