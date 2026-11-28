
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    Index,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.database import Base
from app.domain.execution_status import ExecutionStatus


class AgentExecution(Base):

    __tablename__ = "agent_executions"

    __table_args__ = (

        Index(
            "ix_agent_execution_company_status",
            "company_id",
            "status",
        ),

        CheckConstraint(
            "status IN ("
            "'created', "
            "'running', "
            "'waiting_approval', "
            "'completed', "
            "'rejected', "
            "'failed'"
            ")",
            name="ck_agent_execution_status",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True,
    )

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        nullable=False,
        index=True,
    )

    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("conversations.id"),
        nullable=False,
        index=True,
    )

    thread_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ExecutionStatus.CREATED.value,
    )

    input_message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    output_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
