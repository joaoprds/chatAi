
from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from langgraph.types import interrupt

from app.ai.hitl.state import ApprovalState


# ==========================================
# NODE 1: PREPARE ACTION
# ==========================================

def prepare_action(state: ApprovalState):

    return {
        "status": "pending",
        "result": "",
    }


# ==========================================
# NODE 2: HUMAN APPROVAL
# ==========================================

def human_approval(state: ApprovalState):

    decision = interrupt({
        "type": "human_approval_required",
        "company_id": state["company_id"],
        "action": state["action"],
        "resource_id": state["resource_id"],
        "reason": state["reason"],
        "message": "Do you approve this operation?",
    })

    if not isinstance(decision, bool):

        raise ValueError(
            "Approval decision must be a boolean."
        )

    return {
        "approved": decision,
        "status": (
            "approved"
            if decision
            else "rejected"
        ),
    }


# ==========================================
# NODE 3: EXECUTE ACTION
# ==========================================

def execute_action(state: ApprovalState):

    if state["approved"] is not True:

        raise PermissionError(
            "Operation was not approved."
        )

    return {
        "status": "completed",
        "result": (
            f"Simulation: action {state['action']} "
            f"for resource {state['resource_id']} "
            f"completed successfully."
        ),
    }


# ==========================================
# NODE 4: REJECT ACTION
# ==========================================

def reject_action(state: ApprovalState):

    return {
        "status": "rejected",
        "result": (
            "Operation rejected. "
            "No business data was modified."
        ),
    }


# ==========================================
# CONDITIONAL ROUTING
# ==========================================

def route_after_approval(state: ApprovalState):

    if state["approved"] is True:

        return "execute"

    return "reject"


# ==========================================
# GRAPH DEFINITION
# ==========================================

builder = StateGraph(ApprovalState)

builder.add_node(
    "prepare",
    prepare_action,
)

builder.add_node(
    "approval",
    human_approval,
)

builder.add_node(
    "execute",
    execute_action,
)

builder.add_node(
    "reject",
    reject_action,
)

builder.add_edge(
    START,
    "prepare",
)

builder.add_edge(
    "prepare",
    "approval",
)

builder.add_conditional_edges(
    "approval",
    route_after_approval,
    {
        "execute": "execute",
        "reject": "reject",
    },
)

builder.add_edge(
    "execute",
    END,
)

builder.add_edge(
    "reject",
    END,
)


def build_approval_graph(checkpointer):

    return builder.compile(
        checkpointer=checkpointer,
    )
