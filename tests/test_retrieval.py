from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from sqlalchemy import func, select

from app.ai.embeddings import BATCH_SIZE, DIMENSIONS, OpenAIEmbedder
from app.ai.fake_embedder import FakeEmbedder
from app.ai.gateway import InvalidReply
from app.models import ChunkEmbedding
from app.services.document_service import DocumentService
from app.services.retrieval_service import RetrievalService

KEY = "politica-trocas"
V15 = '{"pages":["Entrega em casa","O prazo de troca é 15 dias"]}'.encode()
V30 = '{"pages":["Entrega em casa","O prazo de troca é 30 dias"]}'.encode()
QUESTION = "Qual o prazo de troca?"


def save(db, company, raw, key=KEY):
    DocumentService(db).ingest(company, key, "p.json", raw)


def test_search_returns_closest_chunk_with_source(inventory):
    service = RetrievalService(inventory, FakeEmbedder())
    save(inventory, 1, V15)
    assert service.index(1, KEY) == 2
    best, other = service.search(1, QUESTION)
    assert (best.key, best.version, best.page, best.paragraph) == (KEY, 1, 2, 1)
    assert "15 dias" in best.text and 1 >= best.score > other.score
    assert len(service.search(1, QUESTION, limit=1)) == 1


def test_index_only_embeds_missing_chunks(inventory):
    embedder = FakeEmbedder()
    service = RetrievalService(inventory, embedder)
    save(inventory, 1, V15)
    assert [service.index(1, KEY), service.index(1, KEY)] == [2, 0]
    assert len(embedder.texts) == 2


def test_search_uses_only_current_version(inventory):
    service = RetrievalService(inventory, FakeEmbedder())
    save(inventory, 1, V15)
    service.index(1, KEY)
    save(inventory, 1, V30)
    # Not indexed yet: nothing is better than an outdated answer.
    assert service.search(1, QUESTION) == []
    service.index(1, KEY)
    hits = service.search(1, QUESTION)
    assert {hit.version for hit in hits} == {2} and "30 dias" in hits[0].text


def test_search_is_isolated_by_company_and_model(inventory):
    service = RetrievalService(inventory, FakeEmbedder())
    for company, raw in ((1, V15), (2, V30)):
        save(inventory, company, raw)
        service.index(company, KEY)
    assert "15 dias" in service.search(1, QUESTION)[0].text
    assert "30 dias" in service.search(2, QUESTION)[0].text
    assert all("30 dias" not in hit.text for hit in service.search(1, QUESTION, limit=20))
    other = FakeEmbedder()
    other.model = "another-model"
    assert RetrievalService(inventory, other).search(1, QUESTION) == []


def test_delete_removes_vectors(inventory):
    service = RetrievalService(inventory, FakeEmbedder())
    save(inventory, 1, V15)
    service.index(1, KEY)
    assert DocumentService(inventory).delete(1, KEY)
    assert service.search(1, QUESTION) == []
    assert inventory.scalar(select(func.count()).select_from(ChunkEmbedding)) == 0


def test_invalid_requests(inventory):
    service = RetrievalService(inventory, FakeEmbedder())
    with pytest.raises(ValueError):
        service.index(1, "missing")
    for question, limit in ((" ", 3), (QUESTION, 0), (QUESTION, 21)):
        with pytest.raises(ValueError):
            service.search(1, question, limit)


def openai_embedder(change=lambda data: data):
    def create(*, input, dimensions, **_):
        data = [SimpleNamespace(index=i, embedding=[float(text)] * dimensions)
                for i, text in enumerate(input)]
        return SimpleNamespace(data=change(data))

    client = Mock()
    client.embeddings.create.side_effect = create
    return OpenAIEmbedder(client), client


def test_openai_batches_and_restores_order():
    embedder, client = openai_embedder(lambda data: data[::-1])
    vectors = embedder.embed([str(i) for i in range(BATCH_SIZE + 1)])
    assert client.embeddings.create.call_count == 2
    assert [vector[0] for vector in vectors] == list(range(BATCH_SIZE + 1))


@pytest.mark.parametrize("change", [
    lambda data: data[:-1],
    lambda data: [data[0], data[0]],
    lambda data: [SimpleNamespace(index=i, embedding=[0.0] * (DIMENSIONS - 1)) for i in range(2)],
])
def test_openai_rejects_incomplete_reply(change):
    embedder, _ = openai_embedder(change)
    with pytest.raises(InvalidReply):
        embedder.embed(["1", "2"])
