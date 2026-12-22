"""Offline ingestion of synthetic, already paginated documents."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from app.domain.document_parser import parse_document


@dataclass(frozen=True)
class Chunk:
    company_id: int
    source: str
    digest: str
    page: int
    paragraph: int
    text: str


class DocumentStore:
    """One current snapshot per company and filename for this local exercise."""

    def __init__(self):
        self._documents: dict[tuple[int, str], tuple[Chunk, ...]] = {}

    def chunks(self, company_id: int, source: str) -> tuple[Chunk, ...]:
        return self._documents.get((company_id, source), ())

    def ingest(self, company_id: int, path: Path) -> bool:
        if company_id <= 0 or path.suffix.lower() != ".json":
            raise ValueError("Expected a positive company ID and a JSON file.")
        raw = path.read_bytes()
        digest = sha256(raw).hexdigest()
        previous = self.chunks(company_id, path.name)
        if previous and previous[0].digest == digest:
            return False

        chunks = [
            Chunk(company_id, path.name, digest, *passage)
            for passage in parse_document(raw)
        ]
        self._documents[company_id, path.name] = tuple(chunks)
        return True


if __name__ == "__main__":
    store = DocumentStore()
    sample = Path(__file__).with_name("politica.json")
    store.ingest(1, sample)
    for chunk in store.chunks(1, sample.name):
        print(f"Empresa {chunk.company_id} | {chunk.source} | p. {chunk.page} "
              f"| § {chunk.paragraph} | {chunk.digest[:12]}\n{chunk.text}")
