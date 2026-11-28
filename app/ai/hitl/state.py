
from typing import TypedDict, Literal


class ApprovalState(TypedDict):

    company_id: int

    action: str

    resource_id: int

    reason: str

    approved: bool | None

    status: Literal[
        "pending",
        "approved",
        "rejected",
        "completed",
    ]

    result: str
