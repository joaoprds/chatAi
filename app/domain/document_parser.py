"""Split synthetic, already paginated documents. No database or network access."""
from typing import Annotated, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class Document(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    # PostgreSQL text cannot store NUL characters.
    pages: list[Annotated[str, StringConstraints(
        strip_whitespace=True, min_length=1, pattern=r"^[^\x00]*$"
    )]] = Field(min_length=1)


class Passage(NamedTuple):
    page: int
    paragraph: int
    text: str


def parse_document(raw: bytes) -> list[Passage]:
    document = Document.model_validate_json(raw)
    return [
        Passage(page_number, position, text.strip())
        for page_number, page in enumerate(document.pages, start=1)
        for position, text in enumerate(page.replace("\r\n", "\n").split("\n\n"), start=1)
        if text.strip()
    ]
