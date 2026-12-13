"""Types owned by ChatAI. No provider SDK or database imports."""
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class GatewayError(RuntimeError):
    """Public errors must not contain prompts, credentials or provider bodies."""


class GatewayTimeout(GatewayError):
    pass


class InvalidReply(GatewayError):
    pass


NonBlank = Annotated[str, StringConstraints(pattern=r"\S")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


class Message(Contract):
    role: Literal["user", "assistant"]
    content: str


class ToolDefinition(Contract):
    name: NonBlank
    description: str
    parameters: dict


class ToolCall(Contract):
    call_id: NonBlank
    name: NonBlank
    arguments: str  # The tool executor owns JSON parsing and business validation.


class ToolTurn(Contract):
    calls: list[ToolCall] = Field(min_length=1)
    # Opaque continuation data. Only the originating adapter interprets it.
    continuation: list[dict] = Field(default_factory=list, repr=False)


class ToolResult(Contract):
    call_id: NonBlank
    output: str


class GenerateRequest(Contract):
    instructions: str
    messages: list[Message | ToolTurn | ToolResult]
    tools: list[ToolDefinition]


class Answer(Contract):
    text: NonBlank


class LLMGateway(Protocol):
    def generate(self, request: GenerateRequest) -> Answer | ToolTurn: ...
