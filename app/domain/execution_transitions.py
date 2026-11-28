
from app.domain.execution_status import ExecutionStatus


class InvalidExecutionTransition(Exception):
    pass


ALLOWED_TRANSITIONS = {

    ExecutionStatus.CREATED: {
        ExecutionStatus.RUNNING,
        ExecutionStatus.FAILED,
    },

    ExecutionStatus.RUNNING: {
        ExecutionStatus.WAITING_APPROVAL,
        ExecutionStatus.COMPLETED,
        ExecutionStatus.FAILED,
    },

    ExecutionStatus.WAITING_APPROVAL: {
        ExecutionStatus.RUNNING,
        ExecutionStatus.REJECTED,
        ExecutionStatus.FAILED,
    },

    ExecutionStatus.COMPLETED: set(),

    ExecutionStatus.REJECTED: set(),

    ExecutionStatus.FAILED: set(),
}


TERMINAL_STATUSES = {
    ExecutionStatus.COMPLETED,
    ExecutionStatus.REJECTED,
    ExecutionStatus.FAILED,
}


def validate_transition(
    current_status: ExecutionStatus,
    next_status: ExecutionStatus,
) -> None:

    allowed = ALLOWED_TRANSITIONS[current_status]

    if next_status not in allowed:

        raise InvalidExecutionTransition(
            f"Invalid execution transition: "
            f"{current_status.value} -> "
            f"{next_status.value}"
        )
