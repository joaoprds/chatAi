
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.ai.hitl.graph import build_approval_graph


def create_execution():

    checkpointer = InMemorySaver()

    graph = build_approval_graph(
        checkpointer
    )

    config = {
        "configurable": {
            "thread_id": uuid4().hex,
        }
    }

    initial_state = {
        "company_id": 1,
        "action": "cancel_order",
        "resource_id": 1,
        "reason": "Test cancellation.",
        "approved": None,
        "status": "pending",
        "result": "",
    }

    return graph, config, initial_state


def test_graph_waits_for_approval():

    graph, config, state = create_execution()

    result = graph.invoke(
        state,
        config=config,
    )

    assert "__interrupt__" in result

    assert result["status"] == "pending"

    assert result["approved"] is None

    snapshot = graph.get_state(config)

    assert "approval" in snapshot.next


def test_approved_action():

    graph, config, state = create_execution()

    graph.invoke(
        state,
        config=config,
    )

    result = graph.invoke(
        Command(resume=True),
        config=config,
    )

    assert result["approved"] is True

    assert result["status"] == "completed"

    assert graph.get_state(config).next == ()


def test_rejected_action():

    graph, config, state = create_execution()

    graph.invoke(
        state,
        config=config,
    )

    result = graph.invoke(
        Command(resume=False),
        config=config,
    )

    assert result["approved"] is False

    assert result["status"] == "rejected"

    assert "No business data" in result["result"]

    assert graph.get_state(config).next == ()
