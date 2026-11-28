
import pytest

from app.domain.execution_status import ExecutionStatus

from app.domain.execution_transitions import (
    validate_transition,
    InvalidExecutionTransition,
)


@pytest.mark.parametrize(
    "current_status,next_status",
    [
        (
            ExecutionStatus.CREATED,
            ExecutionStatus.RUNNING,
        ),
        (
            ExecutionStatus.RUNNING,
            ExecutionStatus.COMPLETED,
        ),
        (
            ExecutionStatus.RUNNING,
            ExecutionStatus.WAITING_APPROVAL,
        ),
        (
            ExecutionStatus.WAITING_APPROVAL,
            ExecutionStatus.RUNNING,
        ),
        (
            ExecutionStatus.WAITING_APPROVAL,
            ExecutionStatus.REJECTED,
        ),
        (
            ExecutionStatus.RUNNING,
            ExecutionStatus.FAILED,
        ),
    ],
)
def test_valid_transition(
    current_status,
    next_status,
):

    validate_transition(
        current_status,
        next_status,
    )


@pytest.mark.parametrize(
    "current_status,next_status",
    [
        (
            ExecutionStatus.COMPLETED,
            ExecutionStatus.RUNNING,
        ),
        (
            ExecutionStatus.REJECTED,
            ExecutionStatus.RUNNING,
        ),
        (
            ExecutionStatus.FAILED,
            ExecutionStatus.COMPLETED,
        ),
        (
            ExecutionStatus.CREATED,
            ExecutionStatus.COMPLETED,
        ),
    ],
)
def test_invalid_transition(
    current_status,
    next_status,
):

    with pytest.raises(
        InvalidExecutionTransition
    ):

        validate_transition(
            current_status,
            next_status,
        )
