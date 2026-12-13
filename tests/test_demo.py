from fastapi.testclient import TestClient
from rag.api import create_app


def test_demo_is_served(tmp_path):
    response = TestClient(create_app(tmp_path / "index.db")).get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Knowledge Service" in response.text
