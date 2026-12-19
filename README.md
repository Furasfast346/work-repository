# Knowledge Service

[![CI](https://github.com/Furasfast346/work-repository/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Furasfast346/work-repository/actions/workflows/tests.yml)

Document search and question answering with inspectable citations. Runs locally in extractive mode without an LLM key; an OpenAI-compatible endpoint adds generation and optional semantic retrieval.

**Python · FastAPI · SQLite FTS5 · BM25 · embeddings · Docker**

## Try it

```bash
docker compose up --build
```

Open [the demo](http://localhost:8000) or [Swagger](http://localhost:8000/docs). Load the sample runbooks, ask “How do I rotate access tokens?”, and inspect the passages used in the answer. You can also add, replace and delete your own text documents.

## How it works

```mermaid
flowchart LR
    D[Documents] --> C[Overlapping chunks]
    C --> F[(SQLite FTS5)]
    C --> E[Optional embeddings]
    E --> V[(Vector data)]
    Q[Question] --> B[BM25]
    Q --> S[Optional cosine search]
    F --> B
    V --> S
    B --> R[Reciprocal rank fusion]
    S --> R
    R --> A[Extractive or generated answer]
    A --> X[Citation ID validation]
```

Ingestion computes embeddings before replacing a document in a short transaction. If the embedding provider returns invalid vectors, the previous document remains intact. Direct index callers must request an integer search limit between 1 and 100. Lexical and semantic candidates are combined by rank rather than comparing incompatible scores.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| POST | /documents | Add or replace text |
| GET | /documents | List indexed sources |
| DELETE | /documents?source=… | Remove a source |
| POST | /search | Return matching passages |
| POST | /ask | Answer with cited passages |
| GET | /health | Check database access |

```bash
curl -X POST http://localhost:8000/documents -H 'Content-Type: application/json' -d '{"source":"runbook","text":"Rotate access tokens in account settings."}'
curl -X POST http://localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"How do I rotate tokens?"}'
```

## Development and evaluation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m rag.evaluate
uvicorn rag.api:factory --factory
```

Set `LLM_BASE_URL` (including /v1 if required), `LLM_MODEL` and optionally `LLM_API_KEY` for generation. Set `EMBEDDING_MODEL` for semantic search. Use a fresh index or reingest documents after changing the embedding model. These variables are for the local process; pass them explicitly to the container if using Docker. External providers receive document content and questions.

The evaluation measures Recall@3 and MRR@3 on six synthetic retrieval examples. CI also builds the image and exercises ingestion and answering over HTTP. Tests use deterministic model substitutes, not a paid API.

## Trade-offs

Single-user local demo, not a hosted multi-tenant service. Vector retrieval uses a bounded exact scan, not an ANN index. Citation validation checks passage identifiers, not factual entailment. Authentication, quotas and live model evaluation are outside the current scope.

[Previous research (legacy branch)](https://github.com/Furasfast346/work-repository/tree/archive/legacy-research)
