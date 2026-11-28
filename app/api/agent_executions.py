
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy.orm import Session

from app.api.deps import get_db

from app.domain.execution_status import ExecutionStatus

from app.schemas.agent_execution import (
    AgentExecutionResponse,
)

from app.services.agent_execution_service import (
    AgentExecutionService,
    ExecutionNotFoundError,
)


router = APIRouter(
    tags=["Agent Executions"],
)


@router.get(
    "/companies/{company_id}/executions",
    response_model=list[AgentExecutionResponse],
)
def list_executions(
    company_id: int,
    status: ExecutionStatus | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):

    service = AgentExecutionService(db)

    return service.list_executions(
        company_id=company_id,
        status=status.value if status else None,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/companies/{company_id}/executions/{execution_id}",
    response_model=AgentExecutionResponse,
)
def get_execution(
    company_id: int,
    execution_id: str,
    db: Session = Depends(get_db),
):

    service = AgentExecutionService(db)

    try:

        return service.get_execution(
            company_id=company_id,
            execution_id=execution_id,
        )

    except ExecutionNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )
