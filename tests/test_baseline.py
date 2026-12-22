import json
from types import SimpleNamespace
from unittest.mock import Mock

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.ai import agent
from app.ai.agent import execute_tool
from app.ai.fake_gateway import FakeGateway
from app.ai.gateway import Answer, GatewayTimeout
from app.ai.openai_gateway import OpenAIGateway
from app.api.deps import get_db
from app.main import app


def test_customer_orders(inventory):
    result = execute_tool(inventory, 1, "get_customer_orders", '{"customer_id":1}')
    assert result["success"] is True
    assert result["customer"] == {"id": 1, "name": "Cliente teste"}
    order, = result["orders"]
    assert order["status"] == "pending"
    assert order["total_amount"] == "25.00"
    assert order["items"] == [
        {"product_id": 1, "quantity": 2, "unit_price": "12.50", "line_total": "25.00"}
    ]


def test_other_company_cannot_read_fixture(inventory):
    stock = execute_tool(inventory, 2, "get_product_stock", '{"sku":"PROD-001"}')
    orders = execute_tool(inventory, 2, "get_customer_orders", '{"customer_id":1}')
    assert stock == {"success": False, "message": "Product not found."}
    assert orders == {"success": False, "message": "Customer not found."}


def test_invalid_order_limit(inventory):
    result = execute_tool(inventory, 1, "get_customer_orders", '{"customer_id":1,"limit":51}')
    assert result["success"] is False
    assert result["message"] == "Invalid tool arguments."


def test_product_and_order_http_contracts(inventory, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: inventory)
    with TestClient(app) as client:
        products = client.get("/api/v1/companies/1/products")
        orders = client.get("/api/v1/companies/1/orders")
        assert products.status_code == orders.status_code == 200
        product, = products.json()
        order, = orders.json()
        assert product["sku"] == "PROD-001"
        assert product["stock_quantity"] == 100
        assert order["total_amount"] == "25.00"
        assert order["items"][0]["product_id"] == product["id"]


def test_assistant_stock_contract(inventory, monkeypatch):
    # Replace only the model. Check the real tool output before composing the reply.
    call = dict(type="function_call", call_id="stock", name="get_product_stock",
                arguments='{"sku":"PROD-001"}')
    item = Mock(type="function_call")
    item.model_dump.return_value = call

    def respond(**request):
        last = request["input"][-1]
        if last.get("role") == "user":
            return SimpleNamespace(status="completed", output=[item])
        assert last["type"] == "function_call_output"
        assert last["call_id"] == "stock"
        quantity = json.loads(last["output"])["product"]["stock_quantity"]
        return SimpleNamespace(status="completed", output=[], output_text=f"{quantity} unidades")

    provider = Mock()
    provider.responses.create.side_effect = respond
    monkeypatch.setattr(agent, "get_gateway", lambda: OpenAIGateway(provider, "synthetic"))
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: inventory)
    with TestClient(app) as client:
        path = "/api/v1/companies/1/assistant"
        response = client.post(path, json={"message": "Saldo de PROD-001?"})
        assert response.status_code == 200, response.text
        body = response.json()
        assert set(body) == {"conversation_id", "execution_id", "answer", "sources"}
        assert body["sources"] == []
        assert isinstance(body["conversation_id"], int)
        assert body["answer"] == "100 unidades"
        execution_id = body["execution_id"]
        assert isinstance(execution_id, str) and execution_id
        execution = client.get(f"/api/v1/companies/1/executions/{execution_id}")
        assert execution.status_code == 200
        assert execution.json()["status"] == "completed"
        assert execution.json()["output_message"] == body["answer"]
        assert inventory.scalar(text(
            "SELECT count(*) FROM checkpoints WHERE thread_id = "
            "(SELECT thread_id FROM agent_executions WHERE id = :id)"
        ), {"id": execution_id}) > 0
        assert client.post(path, json={"message": ""}).status_code == 422
        missing = client.post(path, json={"message": "Olá", "conversation_id": 999999})
        assert missing.status_code == 404


def test_gateway_timeout_preserves_http_error_and_execution_status(inventory, monkeypatch):
    fake = FakeGateway([GatewayTimeout("Model request timed out.")])
    monkeypatch.setattr(agent, "get_gateway", lambda: fake)
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: inventory)
    with TestClient(app) as client:
        response = client.post("/api/v1/companies/1/assistant", json={"message": "Olá"})
        assert response.status_code == 502
        assert response.json() == {"detail": "The AI assistant could not process the request."}
        execution, = client.get("/api/v1/companies/1/executions").json()
        assert execution["status"] == "failed"
        assert execution["error_message"] == "GatewayTimeout"


def test_run_agent_injects_gateway_without_default_provider(inventory, monkeypatch):
    monkeypatch.setattr(agent, "get_gateway", Mock(side_effect=AssertionError))
    first = agent.run_agent(inventory, 1, "Olá", gateway=FakeGateway([Answer(text="Bom dia")]))
    followup = FakeGateway([Answer(text="Tudo bem")])
    second = agent.run_agent(
        inventory, 1, "Como vai?", conversation_id=first["conversation_id"], gateway=followup,
    )
    assert second["answer"] == "Tudo bem"
    assert second["execution_id"] != first["execution_id"]
    assert [item.content for item in followup.requests[0].messages] == [
        "Olá", "Bom dia", "Como vai?",
    ]
