# FinBase AI — FinTech Customer Support Assistant

An AI-powered customer support assistant designed to answer FinBase customer queries using official financial policy and operational documents.

The project uses a Retrieval-Augmented Generation (RAG) architecture to retrieve relevant information from a curated knowledge base and generate answers grounded in the source documents.

> **Project status:** In development. The PDF ingestion, section-aware preprocessing, metadata preservation, and text chunking stages have been implemented and validated. Embeddings, vector storage, retrieval, and answer generation are planned next.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [Knowledge Base](#knowledge-base)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Current Implementation](#current-implementation)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Validation](#validation)
- [Development Roadmap](#development-roadmap)
- [Responsible AI and Grounding](#responsible-ai-and-grounding)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

FinBase AI is a document-grounded customer support assistant for a fictional financial services platform, FinBase.

Customers often need information about financial products, payment processes, account operations, loan policies, and compliance requirements. Finding accurate information across multiple policy documents can be time-consuming.

FinBase AI aims to simplify this process by allowing users to ask questions in natural language and receive concise, contextual answers supported by relevant source documents.

The system is being developed using a modular RAG pipeline:

1. Load and extract content from financial documents.
2. Clean and preprocess extracted text.
3. Split documents into meaningful chunks.
4. Generate vector embeddings.
5. Store embeddings and metadata in a vector database.
6. Retrieve relevant information for user queries.
7. Generate grounded answers using an LLM.
8. Return answers with source references.

---

## Problem Statement

Build an AI-powered FinTech customer support assistant that can understand customer queries and provide accurate answers using a predefined collection of financial policy documents.

The assistant should:

- Understand natural-language customer questions.
- Retrieve relevant information from the knowledge base.
- Generate answers based on retrieved context.
- Provide document references for its answers.
- Avoid unsupported financial or policy claims.
- Clearly communicate when the available knowledge base does not contain sufficient information.

---

## Objectives

- Build an end-to-end Retrieval-Augmented Generation system.
- Implement document-aware preprocessing and chunking.
- Generate semantic embeddings for financial policy content.
- Enable efficient semantic search through a vector database.
- Integrate an LLM for context-grounded response generation.
- Provide source attribution and transparent answers.
- Evaluate retrieval relevance, answer correctness, and grounding.
- Build a simple, accessible customer-facing interface.

---

## Knowledge Base

The initial knowledge base consists of six PDF documents containing FinBase financial policies and operational procedures.

| Document | Domain |
|---|---|
| `sample_1.pdf` | Fixed Deposits & Wealth Products |
| `sample_2.pdf` | Payments, UPI & Refund Settlement SOP |
| `sample_3.pdf` | Credit Cards |
| `sample_4.pdf` | Digital Savings Accounts & Banking Operations |
| `sample_5.pdf` | Personal Loans |
| `sample_6.pdf` | KYC Verification, Compliance & Security |

**Dataset statistics:**

- Total documents: 6
- Total PDF pages: 152
- Extracted section segments: 277
- Initial generated text chunks: 826

These statistics reflect the current ingestion pipeline.

---

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| PDF extraction | PyMuPDF |
| Text processing | Python |
| Embeddings | Sentence Transformers |
| Embedding model | `all-MiniLM-L6-v2` |
| Vector database | ChromaDB |
| LLM provider | Groq |
| Version control | Git, GitHub |

Some technologies listed above are planned integrations and are not yet implemented.

---

## Architecture

### Planned RAG Architecture

```mermaid
flowchart TD
    A[Financial Policy PDFs] --> B[PDF Loader]
    B --> C[Text Preprocessing]
    C --> D[Section-aware Chunking]
    D --> E[Embedding Generation]
    E --> F[ChromaDB Vector Store]

    G[Customer Query] --> H[Query Embedding]
    H --> I[Semantic Retrieval]
    F --> I

    I --> J[Relevant Context]
    J --> K[LLM with Grounded Prompt]
    K --> L[Answer and Source References]
    L --> M[React Chat Interface]
```

### Main Components

**1. Document ingestion**

Extracts text from PDF files while preserving document and page information.

**2. Preprocessing**

Identifies section headings and associates extracted content with the appropriate document domain.

**3. Chunking**

Divides section content into smaller text segments while preserving source and section metadata.

**4. Embedding generation — planned**

Converts text chunks into numerical vector representations using Sentence Transformers.

**5. Vector storage — planned**

Stores embeddings and associated metadata in ChromaDB for semantic retrieval.

**6. Retrieval — planned**

Finds relevant document chunks based on the semantic similarity of a customer's query.

**7. Answer generation — planned**

Uses an LLM to formulate answers using retrieved context, with instructions to avoid unsupported claims.

**8. User interface — planned**

Provides a conversational interface with answers and source references.

---

## Project Structure

The repository is being organized into modular backend and frontend components.

```text
FinBase-AI/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   └── config.py
│   │   │
│   │   ├── ingestion/
│   │   │   ├── loader.py
│   │   │   ├── preprocessor.py
│   │   │   └── chunker.py
│   │   │
│   │   ├── retrieval/       # Planned
│   │   ├── generation/     # Planned
│   │   ├── rag/            # Planned
│   │   ├── api/            # Planned
│   │   ├── schemas/        # Planned
│   │   └── main.py
│   │
│   ├── data/
│   │   ├── raw/            # Source PDFs (not committed)
│   │   └── processed/      # Generated data (not committed)
│   │
│   ├── scripts/
│   │   ├── test_loader.py
│   │   ├── test_preprocessors.py
│   │   ├── inspect_headings.py
│   │   └── test_chunker.py
│   │
│   ├── storage/            # Planned vector storage
│   └── pyproject.toml
│
├── frontend/
│   └── React + Vite application
│
├── evaluation/             # Planned evaluation datasets and scripts
├── docs/                   # Architecture and technical documentation
├── .gitignore
└── README.md
```

The structure will expand as additional components are implemented.

---

## Current Implementation

### 1. PDF Loading

Implemented using PyMuPDF.

- Loads all PDF files from the raw data directory.
- Extracts text page by page.
- Preserves the original document filename.
- Records the original page number.
- Skips pages without extractable text.
- Handles extraction errors with descriptive exceptions.

### 2. Section-aware Preprocessing

Implemented section-heading detection and metadata association.

Each extracted section segment preserves:

- `content`
- `domain`
- `source`
- `page_number`
- `section_number`
- `section_title`

Document-to-domain mapping is maintained centrally in the backend configuration.

### 3. Text Chunking

Implemented configurable text chunking.

| Parameter | Value |
|---|---:|
| Chunk size | 1,000 characters |
| Chunk overlap | 150 characters |
| Total generated chunks | 826 |

The chunking implementation attempts to respect paragraph and sentence boundaries while maintaining the configured size limit.

Every generated chunk retains its document and section metadata.

### 4. Validation Results

The current ingestion and chunking pipeline has been tested against all six source PDFs.

| Validation | Result |
|---|---|
| PDF extraction | Passed |
| Section preprocessing | Passed |
| Metadata preservation | Passed |
| Chunk size validation | Passed |
| Empty chunk validation | Passed |
| Section metadata validation | Passed |
| Synthetic overlap validation | Passed |

**Current dataset processing summary:**

```text
PDF documents:          6
Pages extracted:       152
Section segments:      277
Generated chunks:      826

Oversized chunks:        0
Empty chunks:            0
Missing metadata:        0
Invalid section refs:    0

Chunk size:           1000
Chunk overlap:         150

Status: All validations passed
```

---

## Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/FinBase-AI.git

cd FinBase-AI
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Set up the backend

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the current backend dependencies:

```bash
pip install fastapi uvicorn pymupdf pydantic pydantic-settings python-dotenv
```

Install the additional RAG dependencies when beginning the embedding and vector-storage stages:

```bash
pip install sentence-transformers chromadb
```

### 3. Add the source documents

Place the six FinBase PDF documents inside:

```text
backend/data/raw/
```

The PDF files are excluded from Git to avoid committing source datasets unnecessarily.

### 4. Run the ingestion validation

From the backend directory:

```bash
python -m scripts.test_loader
```

Run preprocessing validation:

```bash
python -m scripts.test_preprocessors
```

Run chunking validation:

```bash
python -m scripts.test_chunker
```

---

## Configuration

Application configuration is maintained in the backend's core configuration module.

Document-to-domain mapping:

```python
DOCUMENT_DOMAINS = {
    "sample_1.pdf": "fixed_deposits",
    "sample_2.pdf": "payments",
    "sample_3.pdf": "credit_cards",
    "sample_4.pdf": "savings_accounts",
    "sample_5.pdf": "personal_loans",
    "sample_6.pdf": "kyc_security",
}
```

Chunking configuration:

```python
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
```

Future external service credentials, including the Groq API key, will be configured using environment variables.

Never commit API keys, credentials, or `.env` files to version control.

---

## Validation

The project follows an incremental implementation and validation approach.

Each major component is tested independently before integration into the complete RAG pipeline.

Planned evaluation dimensions include:

| Dimension | What it measures |
|---|---|
| Retrieval relevance | Whether retrieved chunks are relevant to the query |
| Retrieval coverage | Whether important supporting information is retrieved |
| Answer correctness | Whether the generated answer is factually correct |
| Groundedness | Whether claims are supported by retrieved context |
| Citation accuracy | Whether references point to the correct source |
| Abstention quality | Whether the assistant avoids answering unsupported questions |
| Latency | Time taken to retrieve and generate an answer |

A small question-and-answer evaluation dataset will be created from the six source documents.

---

## Development Roadmap

The project is being developed incrementally.

- [x] Initialize backend and frontend projects.
- [x] Load PDF documents using PyMuPDF.
- [x] Extract text page by page.
- [x] Implement section-aware preprocessing.
- [x] Preserve document and section metadata.
- [x] Implement configurable text chunking.
- [x] Validate the ingestion and chunking pipeline.
- [ ] Generate embeddings using Sentence Transformers.
- [ ] Store vectors and metadata in ChromaDB.
- [ ] Implement semantic retrieval.
- [ ] Evaluate retrieval quality.
- [ ] Integrate Groq LLM.
- [ ] Implement context-grounded answer generation.
- [ ] Add source citations and references.
- [ ] Implement abstention for unsupported questions.
- [ ] Build FastAPI chat endpoints.
- [ ] Develop the React chat interface.
- [ ] Add end-to-end tests.
- [ ] Evaluate answer quality and groundedness.
- [ ] Deploy the application.
- [ ] Document architecture, tradeoffs, and evaluation results.

### Potential Improvements

Once the core pipeline is working, additional improvements may include:

- Hybrid search combining semantic and keyword retrieval.
- Reranking retrieved chunks.
- Query rewriting.
- Conversation memory.
- Streaming responses.
- Response caching.
- Confidence and retrieval-quality indicators.
- Automated evaluation and observability.
- Docker-based deployment.

These are potential extensions, not current capabilities.

---

## Responsible AI and Grounding

FinBase AI is intended to provide document-grounded customer support, not independent financial advice.

The assistant should follow these principles:

1. Use retrieved knowledge-base content as the basis for policy-related answers.
2. Avoid inventing interest rates, fees, eligibility criteria, timelines, or financial policies.
3. Provide source references wherever possible.
4. Clearly state when the available documents do not contain sufficient information.
5. Distinguish documented policy information from general explanations.
6. Avoid presenting unsupported assumptions as official FinBase policy.

The goal is to make responses useful, traceable, and grounded in the available documentation.

---

## Contributing

This project is currently under active development.

The codebase is organized into independent modules to keep ingestion, retrieval, generation, and API responsibilities separate.

For changes:

1. Keep components modular.
2. Validate changes before integrating them.
3. Add tests for new functionality.
4. Avoid committing generated datasets, local databases, credentials, or environment files.
5. Use meaningful Git commit messages.

---

## License

License information will be added when the project's distribution terms are finalized.

---

**FinBase AI** — Making financial policy information easier to access through grounded AI-powered assistance.