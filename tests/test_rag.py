import pytest
from fastapi.testclient import TestClient
from rag.api import create_app
from rag.index import Index, chunks, reciprocal_rank
from rag.service import answer_question


class Embeddings:
    def embed(self, texts):
        return [[1.0, 0.0] if "refund" in text or "reimburse" in text else [0.0, 1.0]
                for text in texts]


class BadGenerator:
    def answer(self, question, hits):
        return {"answer": "invented", "citations": [99999]}


def test_chunk_overlap():
    assert list(chunks("a b c d e", 3, 1)) == ["a b c", "c d e"]


def test_replace_delete_and_persist(tmp_path):
    path = tmp_path / "index.db"
    index = Index(path)
    index.ingest("guide", "old password")
    index.ingest("guide", "new token")
    index = Index(path)
    assert not index.search("password")
    assert index.search("token")[0].source == "guide"
    assert index.documents() == [{"source": "guide", "chunks": 1}]
    assert index.delete("guide") == 1
    assert not index.search("token")


def test_semantic_retrieves_paraphrase_and_replaces_vectors(tmp_path):
    index = Index(tmp_path / "index.db", Embeddings())
    index.ingest("billing", "refund policy")
    index.ingest("network", "network timeout")
    assert index.search("reimburse")[0].source == "billing"
    index.ingest("billing", "new password")
    assert not index.search("reimburse")
    assert index.delete("billing") == 1


def test_fusion_rewards_agreement():
    assert reciprocal_rank([1, 2], [3, 2])[0] == 2


def test_invalid_citation(tmp_path):
    index = Index(tmp_path / "index.db")
    index.ingest("guide", "rotate tokens")
    with pytest.raises(ValueError):
        answer_question(index, BadGenerator(), "tokens")


def test_api(tmp_path):
    client = TestClient(create_app(tmp_path / "index.db"))
    assert client.post("/documents", json={"source": "guide", "text": "rotate tokens"}).status_code == 201
    assert client.get("/documents").json() == [{"source": "guide", "chunks": 1}]
    result = client.post("/ask", json={"question": "tokens"}).json()
    assert result["mode"] == "extractive"
    assert result["citations"][0]["source"] == "guide"
    assert client.post("/search", json={"question": "tokens"}).json()[0]["source"] == "guide"
    assert client.delete("/documents", params={"source": "guide"}).status_code == 200
    assert client.post("/ask", json={"question": "tokens"}).json()["mode"] == "abstain"
    assert client.delete("/documents", params={"source": "guide"}).status_code == 404


def test_invalid_input(tmp_path):
    client = TestClient(create_app(tmp_path / "index.db"))
    assert client.post("/documents", json={"source": "guide", "text": "  "}).status_code == 422
    assert client.post("/ask", json={"question": "x", "limit": 99}).status_code == 422


@pytest.mark.parametrize("limit", [0, -1, 101, True, 1.5])
def test_index_rejects_invalid_search_limits(tmp_path, limit):
    index = Index(tmp_path / "index.db")
    index.ingest("guide", "rotate tokens")
    with pytest.raises(ValueError, match="limit must be"):
        index.search("tokens", limit)


def test_failed_embedding_replacement_preserves_old_document(tmp_path):
    class FlakyEmbeddings(Embeddings):
        def embed(self, texts):
            if any("broken" in text for text in texts):
                return [[float("nan"), 0.0] for _ in texts]
            return super().embed(texts)

    index = Index(tmp_path / "index.db", FlakyEmbeddings())
    index.ingest("guide", "refund policy")
    with pytest.raises(ValueError):
        index.ingest("guide", "broken replacement")
    assert index.search("refund")[0].text == "refund policy"
