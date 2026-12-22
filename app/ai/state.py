from typing import NotRequired, TypedDict

from sqlalchemy.orm import Session

from app.ai.embeddings import Embedder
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
    # Passages retrieved in this execution: the only ones the answer may cite.
    sources: NotRequired[list[dict]]


class AgentContext(TypedDict):
    db: Session
    gateway: LLMGateway
    # Present only when the prompt version offers document search.
    embedder: NotRequired[Embedder | None]
