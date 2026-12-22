import pytest
from fastapi.testclient import TestClient

from app.ai.client import get_embedder
from app.ai.fake_embedder import FakeEmbedder
from app.ai.gateway import GatewayTimeout
from app.api.deps import get_db
from app.api.documents import MAX_BYTES
from app.main import app
from app.services.retrieval_service import RetrievalService

URL = "/api/v1/companies/1/documents/politica-trocas"
V15 = b'{"pages":["Prazo: 15 dias"]}'
V30 = b'{"pages":["Prazo: 30 dias"]}'


@pytest.fixture
def client(inventory, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: inventory)
    monkeypatch.setitem(app.dependency_overrides, get_embedder, FakeEmbedder)
    with TestClient(app) as test_client:
        yield test_client


def put(client, content, url=URL):
    return client.put(url, params={"source": "politica.json"}, content=content)


def test_document_lifecycle(client):
    assert put(client, V15).status_code == 201
    assert put(client, V15).status_code == 200
    updated = put(client, V30)
    assert updated.status_code == 201
    assert updated.json()["number"] == 2
    assert client.get(URL).json()["chunks"] == [
        {"page": 1, "paragraph": 1, "text": "Prazo: 30 dias"}
    ]
    assert "15 dias" in client.get(URL, params={"version": 1}).json()["chunks"][0]["text"]
    assert client.get(URL.replace("/1/", "/2/")).status_code == 404
    assert client.delete(URL.replace("/1/", "/2/")).status_code == 404
    assert client.delete(URL).status_code == 204
    assert client.get(URL).status_code == client.delete(URL).status_code == 404


def test_provider_failure_keeps_document_and_retry_indexes_it(client, inventory, monkeypatch):
    class Broken(FakeEmbedder):
        def embed(self, texts):
            raise GatewayTimeout("timeout")

    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_embedder, Broken)
        failed = put(client, V15)
    assert (failed.status_code, failed.json()["indexed"]) == (201, False)
    assert "15 dias" in client.get(URL).json()["chunks"][0]["text"]
    search = RetrievalService(inventory, FakeEmbedder()).search
    assert search(1, "prazo") == []

    retried = put(client, V15)
    assert (retried.status_code, retried.json()["indexed"]) == (200, True)
    assert "15 dias" in search(1, "prazo")[0].text


@pytest.mark.parametrize("url,content,expected", [
    (URL, b"secret-invalid", 422),
    (URL, b'{"pages":[]}', 422),
    (URL, b"x" * (MAX_BYTES + 1), 413),
    (URL.replace("/1/", "/99/"), V15, 404),
    (URL.replace("politica-trocas", "Com%20Espaco"), V15, 422),
])
def test_rejected_uploads(client, url, content, expected):
    response = put(client, content, url)
    assert response.status_code == expected
    assert "secret" not in response.text
