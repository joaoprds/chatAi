
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Conversation
from app.models.agent_execution import AgentExecution

from app.repositories.agent_execution_repository import (
    AgentExecutionRepository,
)

from app.domain.execution_status import ExecutionStatus

from app.domain.execution_transitions import (
    validate_transition,
    TERMINAL_STATUSES,
)


class ExecutionNotFoundError(Exception):
    pass


class AgentExecutionService:

    def __init__(self, db: Session):

        self.db = db

        self.repository = AgentExecutionRepository(db)

    def create_execution(
        self,
        company_id: int,
        conversation_id: int,
        input_message: str,
    ) -> AgentExecution:

        conversation = self.db.scalar(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.company_id == company_id,
            )
        )

        if conversation is None:

            raise ValueError("Conversation not found.")

        execution_id = uuid4().hex

        thread_id = (
            f"company:{company_id}:"
            f"conversation:{conversation_id}:"
            f"execution:{execution_id}"
        )

        execution = AgentExecution(
            id=execution_id,
            company_id=company_id,
            conversation_id=conversation_id,
            thread_id=thread_id,
            input_message=input_message,
            status=ExecutionStatus.CREATED.value,
        )

        return self.repository.create(execution)

    def get_execution(
        self,
        company_id: int,
        execution_id: str,
    ) -> AgentExecution:

        execution = self.repository.get_by_id(
            company_id=company_id,
            execution_id=execution_id,
        )

        if execution is None:

            raise ExecutionNotFoundError(
                "Execution not found."
            )

        return execution

    def transition(
        self,
        company_id: int,
        execution_id: str,
        next_status: ExecutionStatus,
        output_message: str | None = None,
        error_message: str | None = None,
    ) -> AgentExecution:

        execution = self.repository.get_by_id(
            company_id=company_id,
            execution_id=execution_id,
            for_update=True,
        )

        if execution is None:

            raise ExecutionNotFoundError(
                "Execution not found."
            )

        current_status = ExecutionStatus(
            execution.status
        )

        validate_transition(
            current_status=current_status,
            next_status=next_status,
        )

        now = datetime.now(timezone.utc)

        execution.status = next_status.value

        if (
            next_status == ExecutionStatus.RUNNING
            and execution.started_at is None
        ):

            execution.started_at = now

        if next_status in TERMINAL_STATUSES:

            execution.completed_at = now

        if output_message is not None:

            execution.output_message = output_message

        if error_message is not None:

            execution.error_message = error_message

        return self.repository.save(execution)

    def list_executions(
        self,
        company_id: int,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AgentExecution]:

        return self.repository.list_by_company(
            company_id=company_id,
            status=status,
            limit=limit,
            offset=offset,
        )
