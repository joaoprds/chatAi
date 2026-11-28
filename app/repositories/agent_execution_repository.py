
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agent_execution import AgentExecution


class AgentExecutionRepository:

    def __init__(self, db: Session):

        self.db = db

    def create(
        self,
        execution: AgentExecution,
    ) -> AgentExecution:

        self.db.add(execution)

        self.db.flush()

        return execution

    def get_by_id(
        self,
        company_id: int,
        execution_id: str,
        for_update: bool = False,
    ) -> AgentExecution | None:

        statement = select(
            AgentExecution
        ).where(
            AgentExecution.id == execution_id,
            AgentExecution.company_id == company_id,
        )

        if for_update:

            statement = statement.with_for_update()

        return self.db.scalar(statement)

    def list_by_company(
        self,
        company_id: int,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AgentExecution]:

        statement = select(
            AgentExecution
        ).where(
            AgentExecution.company_id == company_id
        )

        if status is not None:

            statement = statement.where(
                AgentExecution.status == status
            )

        statement = (
            statement
            .order_by(
                AgentExecution.created_at.desc(),
                AgentExecution.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def save(
        self,
        execution: AgentExecution,
    ) -> AgentExecution:

        self.db.add(execution)

        self.db.flush()

        return execution
