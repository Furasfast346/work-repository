# Knowledge Service

A document question-answering API with lexical and optional semantic retrieval. Upload text under a source name, search for passages, or ask a question with citations. It runs locally without API keys in extractive mode.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn rag.api:factory --factory
```

Open http://localhost:8000 for the interactive demo, or /docs for the API. The demo includes sample operational runbooks, document ingestion, retrieval and cited answers. No model key is required for extractive mode.

```bash
curl -X POST localhost:8000/documents -H 'Content-Type: application/json' -d '{"source":"runbook","text":"Rotate access tokens in account settings. Revoke the old token."}'
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"How do I rotate tokens?"}'
```

For generation set LLM_BASE_URL (including /v1 when needed), LLM_MODEL and optionally LLM_API_KEY. For semantic search also set EMBEDDING_MODEL; the same endpoint must support /embeddings. Use a fresh database or reingest documents after changing embedding models. A local OpenAI-compatible provider can keep documents on your machine. External providers receive document text and questions.

## Demo flow

1. Load the sample runbooks or add your own text.
2. Search for `rotate access tokens` or ask a question.
3. Inspect the source and exact retrieved passage below the answer.

The demo uses DOM text nodes for document content and model output, not HTML interpolation. It is for local use only.

## Design

- SQLite FTS5 with BM25 for lexical search.
- Optional normalized vectors and exact cosine retrieval, combined with lexical results using reciprocal rank fusion.
- Ingestion computes embeddings before a short atomic replacement transaction. Documents can be listed or deleted.
- Search returns passage IDs, source and text. Generation validates citations against retrieved passages and abstains when no evidence is returned.
- Tests use deterministic embedding and generator doubles. Retrieval evaluation reports Recall@3 and MRR@3 on a small synthetic dataset.

```bash
python -m pytest -q
python -m rag.evaluate
docker compose up --build
```

This is a single-user local service. Vector search is a bounded exact scan, not ANN; model identity must be held constant per index. Citation validation checks identifiers, not factual entailment. Authentication, quotas, live model evaluation and production deployment are not implemented. Do not expose it directly to the internet.

The original research is preserved in the [legacy branch](../../tree/archive/legacy-research).
