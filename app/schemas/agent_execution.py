
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domain.execution_status import ExecutionStatus


class AgentExecutionResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: str

    company_id: int

    conversation_id: int

    status: ExecutionStatus

    input_message: str

    output_message: str | None

    error_message: str | None

    created_at: datetime

    started_at: datetime | None

    completed_at: datetime | None

    updated_at: datetime
