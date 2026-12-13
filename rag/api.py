import os
from pathlib import Path
from dataclasses import asdict

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from .index import Index
from .provider import ChatProvider, EmbeddingProvider
from .service import answer_question


class Document(BaseModel):
    source: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=100_000)

    @field_validator("source", "text")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    limit: int = Field(default=5, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


def create_app(path, generator=None, embedder=None):
    index = Index(path, embedder)
    app = FastAPI(title="Knowledge Service")

    @app.get("/", include_in_schema=False)
    def demo():
        return FileResponse(Path(__file__).parent / "demo.html", media_type="text/html")

    @app.get("/health")
    def health():
        with index.connect() as db:
            db.execute("SELECT 1")
        return {"status": "ok", "semantic": embedder is not None}

    @app.post("/documents", status_code=201)
    def ingest(document: Document):
        try:
            return {"chunks": index.ingest(document.source, document.text)}
        except (ValueError, KeyError, TypeError, IndexError, httpx.HTTPError):
            raise HTTPException(502, "Embedding or indexing failed") from None

    @app.get("/documents")
    def documents():
        return index.documents()

    @app.delete("/documents")
    def delete(source: str = Query(min_length=1, max_length=200)):
        removed = index.delete(source.strip())
        if not removed:
            raise HTTPException(404, "Document not found")
        return {"removed": removed}

    @app.post("/search")
    def search(query: Question):
        try:
            return [asdict(hit) for hit in index.search(query.question, query.limit)]
        except (ValueError, KeyError, TypeError, IndexError, httpx.HTTPError):
            raise HTTPException(502, "Retrieval failed") from None

    @app.post("/ask")
    def ask(query: Question):
        try:
            return answer_question(index, generator, query.question, query.limit)
        except (ValueError, KeyError, TypeError, IndexError, httpx.HTTPError):
            raise HTTPException(502, "Retrieval or generation failed") from None

    return app


def factory():
    url = os.getenv("LLM_BASE_URL")
    model = os.getenv("LLM_MODEL")
    embedding = os.getenv("EMBEDDING_MODEL")
    key = os.getenv("LLM_API_KEY", "")
    if (model or embedding) and not url:
        raise RuntimeError("Set LLM_BASE_URL")
    return create_app(
        os.getenv("INDEX_PATH", "runtime/knowledge.sqlite3"),
        ChatProvider(url, model, key) if model else None,
        EmbeddingProvider(url, embedding, key) if embedding else None,
    )
