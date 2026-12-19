"""Persistent passages, lexical retrieval and optional semantic ranking."""
import json
import math
import re
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


@dataclass(frozen=True)
class Hit:
    id: int
    source: str
    text: str


def chunks(text: str, size: int = 120, overlap: int = 20):
    if not 0 <= overlap < size:
        raise ValueError("invalid overlap")
    words = text.split()
    for start in range(0, len(words), size - overlap):
        yield " ".join(words[start:start + size])
        if start + size >= len(words):
            break


def normalize(vector):
    if not vector or any(not math.isfinite(value) for value in vector):
        raise ValueError("invalid vector")
    norm = math.hypot(*vector)
    if not norm or not math.isfinite(norm):
        raise ValueError("invalid vector norm")
    return [value / norm for value in vector]


def reciprocal_rank(*rankings: list[int]) -> list[int]:
    scores = {}
    for ranking in rankings:
        for rank, passage_id in enumerate(ranking, 1):
            scores[passage_id] = scores.get(passage_id, 0) + 1 / (60 + rank)
    return sorted(scores, key=lambda passage_id: (-scores[passage_id], passage_id))


class Index:
    def __init__(self, path: str | Path, embedder: Embedder | None = None):
        self.path = str(path)
        self.embedder = embedder
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(source UNINDEXED, text)")
            db.execute("CREATE TABLE IF NOT EXISTS vectors (passage_id INTEGER PRIMARY KEY, data TEXT NOT NULL)")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def ingest(self, source: str, text: str) -> int:
        source = source.strip()
        parts = list(chunks(text))
        if not source or not parts:
            raise ValueError("empty source or document")
        vectors = None
        if self.embedder:
            raw = self.embedder.embed(parts)
            if len(raw) != len(parts):
                raise ValueError("invalid embedding count")
            vectors = [normalize(vector) for vector in raw]
            if len({len(vector) for vector in vectors}) != 1:
                raise ValueError("inconsistent vector dimensions")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            self._delete(db, source)
            for i, part in enumerate(parts):
                cursor = db.execute("INSERT INTO passages(source,text) VALUES (?,?)", (source, part))
                if vectors is not None:
                    db.execute("INSERT INTO vectors VALUES (?,?)", (cursor.lastrowid, json.dumps(vectors[i])))
        return len(parts)

    def _delete(self, db, source):
        db.execute("DELETE FROM vectors WHERE passage_id IN (SELECT rowid FROM passages WHERE source=?)", (source,))
        return db.execute("DELETE FROM passages WHERE source=?", (source,)).rowcount

    def delete(self, source: str) -> int:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            return self._delete(db, source)

    def documents(self):
        with self.connect() as db:
            return [{"source": source, "chunks": count} for source, count in
                    db.execute("SELECT source, count(*) FROM passages GROUP BY source ORDER BY source")]

    def search(self, question: str, limit: int = 5) -> list[Hit]:
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer between 1 and 100")
        tokens = list(dict.fromkeys(re.findall(r"[^\W_]+", question, re.UNICODE)))[:32]
        if not tokens:
            return []
        query = " OR ".join('"' + token + '"' for token in tokens)
        candidate_limit = limit * 4
        vector = None
        if self.embedder:
            raw = self.embedder.embed([question])
            if len(raw) != 1:
                raise ValueError("invalid query embedding")
            vector = normalize(raw[0])
        with self.connect() as db:
            db.execute("BEGIN")
            lexical = [row[0] for row in db.execute(
                "SELECT rowid FROM passages WHERE passages MATCH ? ORDER BY bm25(passages), rowid LIMIT ?",
                (query, candidate_limit))]
            semantic = []
            if vector is not None:
                rows = db.execute("SELECT passage_id,data FROM vectors LIMIT 10001").fetchall()
                if len(rows) > 10000:
                    raise ValueError("semantic index exceeds 10000 passages")
                scores = []
                for passage_id, encoded in rows:
                    stored = json.loads(encoded)
                    if len(stored) != len(vector):
                        raise ValueError("embedding dimensions changed; reindex documents")
                    score = sum(a * b for a, b in zip(vector, stored))
                    if score > 0:
                        scores.append((score, passage_id))
                semantic = [i for _, i in sorted(scores, key=lambda item: (-item[0], item[1]))[:candidate_limit]]
            ids = reciprocal_rank(lexical, semantic)[:limit]
            hits = []
            for passage_id in ids:
                row = db.execute("SELECT rowid,source,text FROM passages WHERE rowid=?", (passage_id,)).fetchone()
                if row:
                    hits.append(Hit(*row))
        return hits
