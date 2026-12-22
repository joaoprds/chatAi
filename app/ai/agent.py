
import json

from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.checkpoint import get_checkpointer
from app.ai.citations import cited_sources, strip_citations
from app.ai.client import get_embedder, get_gateway
from app.ai.embeddings import Embedder
from app.ai.gateway import LLMGateway
from app.ai.prompts import get_prompt
from app.core.config import settings

from app.ai.schemas import (
    GetProductStockInput,
    GetCustomerOrdersInput,
    SearchDocumentsInput,
)

from app.ai.tools import (
    get_product_stock,
    get_customer_orders,
    search_documents,
)

from app.models import (
    Conversation,
    ConversationMessage,
)


from app.services.agent_execution_service import (
    AgentExecutionService,
)

from app.domain.execution_status import ExecutionStatus

# ==========================================
# TOOL EXECUTOR
# ==========================================

def execute_tool(
    db: Session,
    company_id: int,
    tool_name: str,
    arguments: str,
    embedder: Embedder | None = None,
) -> dict:

    try:
        parsed_arguments = json.loads(arguments)

        if tool_name == "get_product_stock":

            params = GetProductStockInput.model_validate(
                parsed_arguments
            )

            return get_product_stock(
                db=db,
                company_id=company_id,
                params=params,
            )

        if tool_name == "get_customer_orders":

            params = GetCustomerOrdersInput.model_validate(
                parsed_arguments
            )

            return get_customer_orders(
                db=db,
                company_id=company_id,
                params=params,
            )

        if tool_name == "search_documents" and embedder is not None:

            params = SearchDocumentsInput.model_validate(
                parsed_arguments
            )

            return search_documents(
                db=db,
                company_id=company_id,
                params=params,
                embedder=embedder,
            )

        return {
            "success": False,
            "message": "Unknown tool.",
        }

    except (json.JSONDecodeError, ValidationError) as exc:

        return {
            "success": False,
            "message": "Invalid tool arguments.",
            "details": str(exc),
        }


# ==========================================
# AGENT RUNTIME
# ==========================================


def run_agent(
    db: Session,
    company_id: int,
    user_message: str,
    conversation_id: int | None = None,
    *,
    gateway: LLMGateway | None = None,
    embedder: Embedder | None = None,
) -> dict:

    from app.ai.graph import build_agent_graph

    # Resolve before writing to the database, and keep this revision for every round.
    prompt = get_prompt(settings.assistant_prompt_version)
    execution_service = AgentExecutionService(db)

    # 1. Retrieve or create conversation

    if conversation_id is None:

        conversation = Conversation(
            company_id=company_id,
        )

        db.add(conversation)
        db.flush()

    else:

        conversation = db.scalar(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.company_id == company_id,
            )
        )

        if conversation is None:

            raise ValueError("Conversation not found.")

    current_conversation_id = conversation.id

    # 2. Retrieve conversation history

    history = db.scalars(
        select(ConversationMessage)
        .where(
            ConversationMessage.conversation_id
            == current_conversation_id
        )
        .order_by(ConversationMessage.id.desc())
        .limit(20)
    ).all()

    input_items = [
        {
            "role": message.role,
            "content": strip_citations(message.content),
        }
        for message in reversed(history)
    ]

    # 3. Save user message

    db.add(
        ConversationMessage(
            conversation_id=current_conversation_id,
            role="user",
            content=user_message,
        )
    )

    input_items.append({
        "role": "user",
        "content": user_message,
    })

    # 4. Create execution

    execution = execution_service.create_execution(
        company_id=company_id,
        conversation_id=current_conversation_id,
        input_message=user_message,
    )

    execution_id = execution.id

    thread_id = execution.thread_id

    db.commit()

    # 5. Configure graph

    graph_config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 15,
    }

    initial_state = {
        "company_id": company_id,
        "prompt_version": prompt.version,
        "prompt_sha256": prompt.digest,
        "input_items": input_items,
        "pending_calls": [],
        "answer": "",
        "tool_rounds": 0,
        "sources": [],
    }

    try:

        # 6. Mark execution as running

        execution_service.transition(
            company_id=company_id,
            execution_id=execution_id,
            next_status=ExecutionStatus.RUNNING,
        )

        db.commit()

        # 7. Execute LangGraph

        if prompt.version != "v3":
            embedder = None
        elif embedder is None:
            embedder = get_embedder()

        with get_checkpointer() as checkpointer:

            agent_graph = build_agent_graph(
                checkpointer=checkpointer,
            )

            result = agent_graph.invoke(
                initial_state, # pyright: ignore[reportArgumentType]
                context={
                    "db": db,
                    "gateway": gateway if gateway is not None else get_gateway(),
                    "embedder": embedder,
                },
                config=graph_config, # pyright: ignore[reportArgumentType]
            )

        if result.get("__interrupt__"):

            raise RuntimeError(
                "Interrupt handling is not implemented "
                "in the main agent yet."
            )

        answer = result["answer"]

        sources = (
            cited_sources(answer, result["sources"])
            if prompt.version == "v3"
            else []
        )

        # 8. Save assistant response

        db.add(
            ConversationMessage(
                conversation_id=current_conversation_id,
                role="assistant",
                content=answer,
            )
        )

        # 9. Mark execution as completed

        execution_service.transition(
            company_id=company_id,
            execution_id=execution_id,
            next_status=ExecutionStatus.COMPLETED,
            output_message=answer,
        )

        db.commit()

        return {
            "conversation_id": current_conversation_id,
            "execution_id": execution_id,
            "answer": answer,
            "sources": sources,
        }

    except Exception as exc:

        db.rollback()

        try:

            execution_service.transition(
                company_id=company_id,
                execution_id=execution_id,
                next_status=ExecutionStatus.FAILED,
                error_message=type(exc).__name__,
            )

            db.commit()

        except Exception:

            db.rollback()

            import logging

            logging.getLogger(__name__).exception(
                "Failed to update execution status"
            )

        raise
