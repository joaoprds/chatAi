import json
import re

import pytest
from fastapi.testclient import TestClient

from app.ai import agent
from app.ai.agent import execute_tool, run_agent
from app.ai.citations import cited_sources, strip_citations
from app.ai.fake_embedder import FakeEmbedder
from app.ai.fake_gateway import FakeGateway
from app.ai.gateway import Answer, InvalidReply, ToolCall, ToolTurn
from app.api.deps import get_db
from app.core.config import settings
from app.main import app
from app.services.document_service import DocumentService
from app.services.retrieval_service import RetrievalService

QUESTION = "Qual o prazo de troca?"


class ScriptedRag:
    """Search first, then build the answer from the passages it received."""

    def __init__(self, compose, arguments=None):
        self.compose = compose
        self.arguments = arguments or json.dumps({"question": QUESTION})
        self.requests = []

    def generate(self, request):
        self.requests.append(request)
        last = request.messages[-1]
        if getattr(last, "role", None) == "user":
            return ToolTurn(calls=[ToolCall(
                call_id="d1", name="search_documents", arguments=self.arguments,
            )])
        return Answer(text=self.compose(json.loads(last.output)))


def quote_best(result):
    best = result["passages"][0]
    return f"{best['text']} [doc:{best['id']}]"


@pytest.fixture
def policies(inventory, monkeypatch):
    monkeypatch.setattr(settings, "assistant_prompt_version", "v3")
    for company, days in ((1, 15), (2, 30)):
        raw = json.dumps({"pages": ["Entrega em casa", f"O prazo de troca é {days} dias"]})
        DocumentService(inventory).ingest(company, "trocas", "p.json", raw.encode())
        RetrievalService(inventory, FakeEmbedder()).index(company, "trocas")
    inventory.commit()
    return inventory


def test_answer_with_verified_source_over_http(policies, monkeypatch):
    monkeypatch.setattr(agent, "get_gateway", lambda: ScriptedRag(quote_best))
    monkeypatch.setattr(agent, "get_embedder", FakeEmbedder)
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: policies)
    with TestClient(app) as client:
        for company, days in ((1, 15), (2, 30)):
            response = client.post(
                f"/api/v1/companies/{company}/assistant", json={"message": QUESTION},
            )
            assert response.status_code == 200, response.text
            source, = response.json()["sources"]
            assert (source["key"], source["version"], source["page"]) == ("trocas", 1, 2)
            assert f"{days} dias" in source["text"]


def test_invented_source_fails_execution(policies, monkeypatch):
    monkeypatch.setattr(agent, "get_gateway", lambda: ScriptedRag(lambda _: "90 dias [doc:999999]"))
    monkeypatch.setattr(agent, "get_embedder", FakeEmbedder)
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: policies)
    with TestClient(app) as client:
        response = client.post("/api/v1/companies/1/assistant", json={"message": QUESTION})
        assert response.status_code == 502 and "90 dias" not in response.text
        execution, = client.get("/api/v1/companies/1/executions").json()
        assert (execution["status"], execution["error_message"]) == ("failed", "InvalidReply")


def test_abstention_has_no_sources(policies):
    gateway = ScriptedRag(lambda _: "Não encontrei isso nos documentos.")
    result = run_agent(policies, 1, "Abre domingo?", gateway=gateway, embedder=FakeEmbedder())
    assert result["sources"] == []


def test_model_cannot_choose_the_company(policies):
    arguments = json.dumps({"question": QUESTION, "company_id": 2})
    gateway = ScriptedRag(quote_best, arguments)
    result = run_agent(policies, 1, QUESTION, gateway=gateway, embedder=FakeEmbedder())
    assert "15 dias" in result["answer"]


def test_old_markers_are_removed_from_history(policies):
    embedder = FakeEmbedder()
    first = run_agent(policies, 1, QUESTION, gateway=ScriptedRag(quote_best), embedder=embedder)
    assert re.search(r"\[doc:\d+\]", first["answer"])
    followup = FakeGateway([Answer(text="De nada")])
    run_agent(policies, 1, "Obrigado", first["conversation_id"],
              gateway=followup, embedder=embedder)
    history = [message.content for message in followup.requests[0].messages]
    assert "15 dias" in history[1] and "doc:" not in history[1]


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_older_prompts_do_not_offer_or_run_search(policies, monkeypatch, version):
    monkeypatch.setattr(settings, "assistant_prompt_version", version)
    embedder = FakeEmbedder()
    gateway = ScriptedRag(lambda result: result["message"])
    result = run_agent(policies, 1, QUESTION, gateway=gateway, embedder=embedder)
    assert "search_documents" not in [tool.name for tool in gateway.requests[0].tools]
    assert result["answer"] == "Unknown tool." and embedder.texts == []


def test_blank_question_is_a_tool_error(policies):
    result = execute_tool(policies, 1, "search_documents", '{"question":" "}', FakeEmbedder())
    assert result["success"] is False


def test_citation_rules():
    sources = [{"id": 7}, {"id": 8}]
    assert cited_sources("a [doc:8] b [doc:7] c [doc:8]", sources) == [{"id": 8}, {"id": 7}]
    assert cited_sources("sem fonte", sources) == []
    for answer in ("[doc:9]", "[doc:7, doc:9]", "[doc: 9]", "[doc:x]"):
        with pytest.raises(InvalidReply):
            cited_sources(answer, sources)
    assert strip_citations("15 dias [doc:7]. Fim [doc:7, doc:8]") == "15 dias. Fim"
