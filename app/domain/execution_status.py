
from enum import StrEnum


class ExecutionStatus(StrEnum):

    CREATED = "created"

    RUNNING = "running"

    WAITING_APPROVAL = "waiting_approval"

    COMPLETED = "completed"

    REJECTED = "rejected"

    FAILED = "failed"
