
import json

from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime

from app.ai.state import AgentState, AgentContext
from app.ai.gateway import Answer, GenerateRequest, ToolResult
from app.ai.tool_definitions import tools
from app.ai.agent import execute_tool


MAX_TOOL_ROUNDS = 5


INSTRUCTIONS = """
You are an enterprise operations assistant.

You can answer questions about products, inventory,
customers and orders.

Rules:
- Use available tools when business data is required.
- Never invent inventory quantities or order information.
- Only use information returned by the tools for business data.
- If a tool reports that information was not found,
  communicate that clearly.
- You are a read-only assistant.
- Never claim that you modified business data.
- Answer in the same language as the user.
- Use previous conversation messages to understand context.
"""


# ==========================================
# NODE 1: LLM
# ==========================================

def agent_node(state: AgentState, runtime: Runtime[AgentContext]):
    gateway = runtime.context["gateway"]
    request = GenerateRequest(
        instructions=INSTRUCTIONS,
        messages=state["input_items"],
        tools=tools,
    )
    reply = gateway.generate(request)
    if isinstance(reply, Answer):
        return {"answer": reply.text, "pending_calls": []}

    return {
        "input_items": [*state["input_items"], reply.model_dump(mode="json")],
        "pending_calls": [call.model_dump() for call in reply.calls],
    }


# ==========================================
# NODE 2: TOOL EXECUTION
# ==========================================

def tools_node(
    state: AgentState,
    runtime: Runtime[AgentContext],
):

    db = runtime.context["db"]

    if db is None:
        raise RuntimeError(
            "Database session was not provided."
        )

    results = []

    for tool_call in state["pending_calls"]:

        result = execute_tool(
            db=db,
            company_id=state["company_id"],
            tool_name=tool_call["name"],
            arguments=tool_call["arguments"],
        )

        tool_result = ToolResult(
            call_id=tool_call["call_id"],
            output=json.dumps(result, ensure_ascii=False, default=str),
        )
        results.append(tool_result.model_dump())

    return {
        "input_items": (
            state["input_items"] + results
        ),
        "pending_calls": [],
        "tool_rounds": state["tool_rounds"] + 1,
    }


# ==========================================
# CONDITIONAL ROUTING
# ==========================================

def route_after_agent(state: AgentState):

    if not state["pending_calls"]:
        return END

    if state["tool_rounds"] >= MAX_TOOL_ROUNDS:

        raise RuntimeError(
            "Maximum tool execution rounds exceeded."
        )

    return "tools"


# ==========================================
# GRAPH DEFINITION
# ==========================================

builder = StateGraph(
    AgentState,
    context_schema=AgentContext,
)

builder.add_node(
    "agent",
    agent_node,
)

builder.add_node(
    "tools",
    tools_node,
)

builder.add_edge(
    START,
    "agent",
)

builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        END: END,
    },
)

builder.add_edge(
    "tools",
    "agent",
)


# ==========================================
# GRAPH COMPILATION
# ==========================================

def build_agent_graph(checkpointer):

    return builder.compile(
        checkpointer=checkpointer,
    )
