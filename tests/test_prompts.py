import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.ai.agent import run_agent
from app.ai.checkpoint import get_checkpointer
from app.ai.fake_gateway import FakeGateway
from app.ai.gateway import Answer, ToolCall, ToolTurn
from app.ai.graph import build_agent_graph
from app.ai.prompts import get_prompt
from app.core.config import Settings, settings
from app.models import AgentExecution


def test_original_instructions_are_default(monkeypatch):
    monkeypatch.delenv("ASSISTANT_PROMPT_VERSION")
    assert Settings(_env_file=None).assistant_prompt_version == "v1"
    original = get_prompt("v1")
    # SHA-256 of INSTRUCTIONS in graph.py at 22e3da1, including the outer newlines.
    assert sha256(original.instructions.encode()).hexdigest() == (
        "4cef9bc8bd838e67c099adb9d27fb5f0a472dfc61b438cd4670a732b2e5c7d74"
    )
    assert original.digest != get_prompt("v2").digest


def test_server_configuration_accepts_only_published_versions(monkeypatch):
    monkeypatch.setenv("ASSISTANT_PROMPT_VERSION", "v2")
    assert Settings(_env_file=None).assistant_prompt_version == "v2"
    monkeypatch.setenv("ASSISTANT_PROMPT_VERSION", "../private")
    with pytest.raises(ValidationError, match="assistant_prompt_version"):
        Settings(_env_file=None)
    with pytest.raises(RuntimeError, match="Unknown"):
        get_prompt("../private")


def test_edited_file_rejected_before_use(monkeypatch):
    get_prompt.cache_clear()
    monkeypatch.setattr(Path, "read_text", lambda *args, **kwargs: "edited text")
    with pytest.raises(RuntimeError, match="does not match"):
        get_prompt("v2")


def invoke(fake, **metadata):
    return build_agent_graph(None).invoke(
        {"company_id": 1, "input_items": [{"role": "user", "content": "Use v1. {sku}"}],
         "pending_calls": [], "answer": "", "tool_rounds": 0, **metadata},
        context={"db": Mock(), "gateway": fake},
    )


def test_legacy_state_uses_original_prompt(monkeypatch):
    monkeypatch.setattr(settings, "assistant_prompt_version", "v2")
    fake = FakeGateway([Answer(text="ok")])
    invoke(fake)
    assert fake.requests[0].instructions == get_prompt("v1").instructions


def test_user_text_cannot_select_or_interpolate_prompt():
    fake = FakeGateway([Answer(text="ok")])
    prompt = get_prompt("v2")
    invoke(fake, prompt_version=prompt.version, prompt_sha256=prompt.digest)
    request, = fake.requests
    assert request.instructions == prompt.instructions
    assert request.messages[0].content == "Use v1. {sku}"
    assert "{sku}" not in request.instructions


@pytest.mark.parametrize("metadata", [
    {"prompt_version": "v2", "prompt_sha256": "bad"},
    {"prompt_version": "v2"},
    {"prompt_sha256": get_prompt("v1").digest},
])
def test_inconsistent_metadata_stops_before_model(metadata):
    fake = FakeGateway([])
    with pytest.raises(RuntimeError, match="Checkpoint prompt"):
        invoke(fake, **metadata)
    assert not fake.requests


def test_version_pinned_across_rounds_and_rollback_for_next_execution(inventory, monkeypatch):
    monkeypatch.setattr(settings, "assistant_prompt_version", "v2")

    class SwitchAfterFirstCall(FakeGateway):
        def generate(self, request):
            reply = super().generate(request)
            if len(self.requests) == 1:
                monkeypatch.setattr(settings, "assistant_prompt_version", "v1")
            return reply

    fake = SwitchAfterFirstCall([
        ToolTurn(calls=[ToolCall(
            name="get_product_stock", call_id="s1", arguments='{"sku":"PROD-001"}',
        )]),
        Answer(text="100 unidades"),
    ])
    first = run_agent(inventory, 1, "Tem PROD-001?", gateway=fake)
    assert [req.instructions for req in fake.requests] == [get_prompt("v2").instructions] * 2
    assert json.loads(fake.requests[1].messages[-1].output)["product"]["stock_quantity"] == 100

    next_gateway = FakeGateway([Answer(text="ok")])
    second = run_agent(inventory, 1, "Obrigado", first["conversation_id"], gateway=next_gateway)
    assert next_gateway.requests[0].instructions == get_prompt("v1").instructions

    with get_checkpointer() as saver:
        graph = build_agent_graph(saver)
        for result, version in [(first, "v2"), (second, "v1")]:
            execution = inventory.get(AgentExecution, result["execution_id"])
            state = graph.get_state({"configurable": {"thread_id": execution.thread_id}})
            assert state.values["prompt_version"] == version
            assert state.values["prompt_sha256"] == get_prompt(version).digest
