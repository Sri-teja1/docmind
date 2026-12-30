# DocMind

**Retrieval-augmented PDF analysis and streaming document Q&A**

[![CI](https://github.com/Sri-teja1/docmind/actions/workflows/ci.yml/badge.svg)](https://github.com/Sri-teja1/docmind/actions/workflows/ci.yml)

`Python` · `FastAPI` · `React` · `pgvector` · `Claude`

[Overview](#overview) · [Architecture](#architecture) · [Local setup](#local-setup) · [Verification](#verification)

## Overview

DocMind is a full-stack AI application for asking questions about text-based PDF documents. It retrieves relevant passages through vector similarity search and streams grounded responses from an LLM.

**Status:** Local development; AWS redeployment planned.

## Features

- PDF ingestion, page-aware text extraction and chunking (up to 10 MB)
- Vector embeddings and top-five semantic retrieval with pgvector
- Streaming Claude responses through Server-Sent Events (SSE)
- Multi-document selection and SHA-256 duplicate detection
- Input validation, error handling and page references when available

## Tech stack

| Layer | Technology |
| :--- | :--- |
| Interface | React, Vite, Tailwind CSS |
| API | FastAPI, Python, SSE |
| Retrieval | PostgreSQL, pgvector, sentence-transformers |
| Ingestion | pypdf, LangChain text splitters |
| Model | Anthropic Claude |
| Verification | pytest, ESLint, Vite, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    A[React interface] --> B[FastAPI]
    B --> C[PDF extraction and chunking]
    C --> D[Sentence embeddings]
    D --> E[(PostgreSQL and pgvector)]
    B --> F[Semantic retrieval]
    E --> F
    F --> G[Claude API]
    G -->|SSE answer| A
```

Text is extracted by page, split into 500-character chunks with 50-character overlap, and embedded using all-MiniLM-L6-v2. The five closest passages are passed to Claude as context.

## Repository structure

```text
docmind/
├── docmind-frontend/  # React interface and API client
├── tests/             # API and PDF-processing tests
├── main.py            # FastAPI application
├── schema.sql         # PostgreSQL and pgvector schema
├── compose.yaml       # Local database service
├── requirements.txt
└── .env.example
```

## Local setup

Requires Python 3.10+, Node.js 20+, Docker (or PostgreSQL with pgvector), and an Anthropic API key.

```bash
git clone https://github.com/Sri-teja1/docmind.git
cd docmind
docker compose up -d db
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set ANTHROPIC_API_KEY and DATABASE_URL in .env
uvicorn main:app --reload
```

In another terminal:

```bash
cd docmind-frontend
npm ci
cp .env.example .env.local
npm run dev
```

Open http://localhost:5173. API documentation is available locally at http://localhost:8000/docs. The Compose password is for development only; use `schema.sql` if configuring a separate database.

## Configuration

| Variable | Purpose |
| :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string |
| `ANTHROPIC_API_KEY` | Claude API credentials (server only) |
| `ANTHROPIC_MODEL` | Optional model selection |
| `CORS_ORIGINS` | Allowed frontend origins |
| `VITE_API_BASE_URL` | Frontend API address (default: localhost:8000) |

Never commit credentials or real environment files.

### API

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| GET | `/health` | Process liveness |
| POST | `/upload` | Multipart PDF ingestion; returns session ID |
| POST | `/ask` | JSON session ID and question; returns SSE answer |

## Verification

```bash
pip install pytest httpx reportlab
python -m pytest -q
cd docmind-frontend
npm ci
npm run lint
npm run build
```

API tests exercise PDF extraction and HTTP requests with mocked database, embeddings and Claude services. The full RAG workflow requires a configured database, embedding model and valid API key. Review [CI results](https://github.com/Sri-teja1/docmind/actions).

## Deployment

Planned AWS architecture: S3 + CloudFront for the frontend, EC2 or a container service for FastAPI, and private RDS PostgreSQL with pgvector. Add HTTPS, secret management, authentication, per-user document isolation and usage limits before exposing a public instance.

## Limitations

- Text-based PDFs only; scanned images are not OCR-processed.
- AI answers can be incomplete or inaccurate. Review document passages for important decisions.
- This is a personal-project prototype, not yet a multi-tenant production service. Do not upload sensitive documents to an unprotected public instance.

---

**Developed by Sri Teja Kale** · [Portfolio](https://sri-teja1.github.io/portfolio/) · [LinkedIn](https://www.linkedin.com/in/sritejakale/)
