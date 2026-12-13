from typing import NotRequired, TypedDict

from sqlalchemy.orm import Session

from app.ai.gateway import LLMGateway
from app.ai.prompts import PromptVersion


class AgentState(TypedDict):
    company_id: int
    # Checkpoints created before versioning used the original v1 instructions.
    prompt_version: NotRequired[PromptVersion]
    prompt_sha256: NotRequired[str]
    input_items: list[dict]
    pending_calls: list[dict]
    answer: str
    tool_rounds: int


class AgentContext(TypedDict):
    db: Session
    gateway: LLMGateway
