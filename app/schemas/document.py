from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    page: int
    paragraph: int
    text: str


class DocumentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    number: int
    source: str
    digest: str
    created_at: datetime
    chunks: list[ChunkResponse]
