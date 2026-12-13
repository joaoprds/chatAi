import json
from unittest.mock import Mock

import httpx2
import pytest
from openai import OpenAI
from pydantic import ValidationError

from app.ai import graph
from app.ai.fake_gateway import FakeGateway
from app.ai.gateway import (
    Answer, GatewayError, GatewayTimeout, GenerateRequest, InvalidReply,
    ToolCall, ToolResult, ToolTurn,
)
from app.ai.openai_gateway import OpenAIGateway
from app.ai.tool_definitions import tools


def request():
    return GenerateRequest(
        instructions="Use somente as ferramentas permitidas.",
        messages=[{"role": "user", "content": "Saldo e pedidos?"}],
        tools=tools,
    )


def invoke(gateway):
    return graph.build_agent_graph(None).invoke(
        {"company_id": 7, "input_items": [{"role": "user", "content": "Saldo e pedidos?"}],
         "pending_calls": [], "answer": "", "tool_rounds": 0},
        context={"gateway": gateway, "db": Mock()},
    )


def test_fake_is_scoped_to_one_execution():
    first = FakeGateway([Answer(text="Olá!")])
    other = FakeGateway([Answer(text="Outra execução")])
    assert invoke(first)["answer"] == "Olá!"
    assert invoke(other)["answer"] == "Outra execução"
    assert first.requests[0].messages[0].content == "Saldo e pedidos?"
    with pytest.raises(GatewayError, match="No scripted"):
        invoke(first)


def test_graph_correlates_multiple_calls(monkeypatch):
    fake = FakeGateway([
        ToolTurn(calls=[
            ToolCall(name="get_product_stock", call_id="s", arguments='{"sku":"A"}'),
            ToolCall(name="get_customer_orders", call_id="p", arguments='{"customer_id":1}'),
        ]),
        Answer(text="Resposta de teste"),
    ])
    execute = Mock(side_effect=[{"stock": 100}, {"orders": []}])
    monkeypatch.setattr(graph, "execute_tool", execute)
    state = invoke(fake)
    assert state["tool_rounds"] == 1
    assert state["answer"] == "Resposta de teste"
    assert len(fake.requests) == 2
    assert [call.kwargs["company_id"] for call in execute.call_args_list] == [7, 7]
    assert [call.kwargs["tool_name"] for call in execute.call_args_list] == [
        "get_product_stock", "get_customer_orders",
    ]
    results = fake.requests[1].messages[-2:]
    assert [(item.call_id, json.loads(item.output)) for item in results] == [
        ("s", {"stock": 100}), ("p", {"orders": []}),
    ]


def test_empty_text_and_malformed_turn_rejected():
    with pytest.raises(ValidationError):
        Answer(text="   ")
    with pytest.raises(ValidationError):
        ToolTurn(calls=[])


def provider(handler):
    # The real SDK serializes and parses requests with an in-process HTTP transport.
    return OpenAI(
        api_key="synthetic-key", base_url="https://example.invalid/v1", max_retries=0,
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
    )


def test_sdk_round_trip_preserves_continuation():
    sent = []
    output = [
        {"type": "reasoning", "id": "rs_test", "summary": []},
        {"type": "function_call", "call_id": "c1", "name": "get_product_stock",
         "arguments": '{"sku":"A"}', "id": "fc_test"},
    ]

    def respond(req):
        sent.append(json.loads(req.content))
        items = output if len(sent) == 1 else [
            {"type": "message", "role": "assistant", "id": "msg_test", "status": "completed",
             "content": [{"type": "output_text", "text": "100 unidades", "annotations": []}]}
        ]
        return httpx2.Response(200, json={"status": "completed", "output": items})

    with provider(respond) as client:
        gateway = OpenAIGateway(client, "synthetic")
        req = request()
        turn = gateway.generate(req)
        assert isinstance(turn, ToolTurn)
        assert turn.calls[0].call_id == "c1"
        req.messages.extend([turn, ToolResult(call_id="c1", output="100")])
        assert gateway.generate(req) == Answer(text="100 unidades")
    assert sent[0]["model"] == "synthetic"
    assert sent[0]["instructions"] == req.instructions
    assert sent[0]["tools"] == [{"type": "function", "strict": True, **t} for t in tools]
    assert sent[1]["input"] == [
        {"role": "user", "content": "Saldo e pedidos?"}, *output,
        {"type": "function_call_output", "call_id": "c1", "output": "100"},
    ]


@pytest.mark.parametrize("status,items", [
    ("incomplete", []),
    ("completed", []),
    ("completed", [{"type": "function_call", "arguments": "private"}]),
    ("completed", [{"type": "function_call", "call_id": "c", "name": "x", "arguments": "{}"}] * 2),
])
def test_invalid_response_is_not_executable(status, items):
    def respond(req):
        return httpx2.Response(200, json={"status": status, "output": items})

    with provider(respond) as client, pytest.raises(InvalidReply) as err:
        OpenAIGateway(client, "synthetic").generate(request())
    assert "private" not in str(err.value)


@pytest.mark.parametrize("timeout", [True, False])
def test_provider_error_is_sanitized(timeout, caplog):
    def respond(req):
        if timeout:
            raise httpx2.ReadTimeout("private-value", request=req)
        return httpx2.Response(503, json={"error": {"message": "private-value"}})

    expected = GatewayTimeout if timeout else GatewayError
    with provider(respond) as client, pytest.raises(expected) as err:
        OpenAIGateway(client, "synthetic").generate(request())
    assert "private-value" not in str(err.value) + caplog.text
    assert "synthetic-key" not in caplog.text
