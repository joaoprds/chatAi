
import sys

from uuid import uuid4

from langgraph.types import Command

from app.ai.checkpoint import get_checkpointer
from app.ai.hitl.graph import build_approval_graph


def start_execution():

    execution_id = uuid4().hex

    thread_id = f"hitl:lab:{execution_id}"

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    initial_state = {
        "company_id": 1,
        "action": "cancel_order",
        "resource_id": 1,
        "reason": "Customer requested cancellation.",
        "approved": None,
        "status": "pending",
        "result": "",
    }

    with get_checkpointer() as checkpointer:

        graph = build_approval_graph(
            checkpointer
        )

        result = graph.invoke(
            initial_state,
            config=config,
        )

        print("\nEXECUTION STARTED")

        print("Thread ID:", thread_id)

        print("\nCURRENT STATE:")

        print(result)

        snapshot = graph.get_state(config)

        print("\nNEXT NODES:")

        print(snapshot.next)

        print("\nINTERRUPTS:")

        print(result.get("__interrupt__", []))


def resume_execution(
    thread_id: str,
    approved: bool,
):

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    with get_checkpointer() as checkpointer:

        graph = build_approval_graph(
            checkpointer
        )

        snapshot = graph.get_state(config)

        if not snapshot.values:

            raise ValueError(
                "Execution not found."
            )

        if (
            snapshot.values.get("status") != "pending"
            or "approval" not in snapshot.next
        ):

            raise ValueError(
                "Execution is not awaiting approval."
            )

        result = graph.invoke(
            Command(resume=approved),
            config=config,
        )

        print("\nEXECUTION RESUMED")

        print("\nFINAL STATE:")

        print(result)

        snapshot = graph.get_state(config)

        print("\nNEXT NODES:")

        print(snapshot.next)


if __name__ == "__main__":

    if len(sys.argv) == 2:

        if sys.argv[1] == "start":

            start_execution()

        else:

            raise SystemExit(
                "Invalid command."
            )

    elif len(sys.argv) == 4:

        command = sys.argv[1]

        thread_id = sys.argv[2]

        decision = sys.argv[3].lower()

        if command != "resume":

            raise SystemExit(
                "Invalid command."
            )

        if decision not in ("true", "false"):

            raise SystemExit(
                "Decision must be true or false."
            )

        resume_execution(
            thread_id=thread_id,
            approved=decision == "true",
        )

    else:

        print(
            "Start: python -m scripts.test_hitl start"
        )

        print(
            "Resume: python -m scripts.test_hitl "
            "resume THREAD_ID true"
        )
