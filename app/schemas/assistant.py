from pydantic import BaseModel, Field


class AssistantRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000,
    )

    conversation_id: int | None = None


class Source(BaseModel):
    id: int
    key: str
    version: int
    page: int
    paragraph: int
    text: str


class AssistantResponse(BaseModel):
    conversation_id: int
    execution_id: str
    answer: str
    # Built by the server from the passages it retrieved, never by the model.
    sources: list[Source] = Field(default_factory=list)
