from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, aliased

from app.ai.embeddings import Embedder
from app.models import ChunkEmbedding, Document, DocumentChunk, DocumentVersion
from app.services.document_service import DocumentService


@dataclass(frozen=True)
class SearchHit:
    id: int
    key: str
    version: int
    page: int
    paragraph: int
    text: str
    score: float


class RetrievalService:
    """The caller owns the transaction, as in DocumentService."""

    def __init__(self, db: Session, embedder: Embedder):
        self.db = db
        self.embedder = embedder

    def index(self, company_id: int, key: str) -> int:
        """Embed the current version. Return how many chunks were still missing."""
        version = DocumentService(self.db).get_version(company_id, key)
        if version is None:
            raise ValueError("Document not found.")

        done = set(self.db.scalars(
            select(ChunkEmbedding.chunk_id)
            .join(DocumentChunk, DocumentChunk.id == ChunkEmbedding.chunk_id)
            .where(
                DocumentChunk.version_id == version.id,
                ChunkEmbedding.model == self.embedder.model,
            )
        ))
        missing = [chunk for chunk in version.chunks if chunk.id not in done]
        if not missing:
            return 0

        vectors = self.embedder.embed([chunk.text for chunk in missing])
        self.db.execute(
            insert(ChunkEmbedding)
            .values([
                {"chunk_id": chunk.id, "model": self.embedder.model, "vector": vector}
                for chunk, vector in zip(missing, vectors, strict=True)
            ])
            .on_conflict_do_nothing()
        )
        return len(missing)

    def search(self, company_id: int, question: str, limit: int = 3) -> list[SearchHit]:
        """Return the closest chunks, even when none of them answers the question."""
        if not question.strip() or not 1 <= limit <= 20:
            raise ValueError("Expected a question and a limit from 1 to 20.")

        vector, = self.embedder.embed([question])
        distance = ChunkEmbedding.vector.cosine_distance(vector)

        other = aliased(DocumentVersion)
        current_number = (
            select(func.max(other.number))
            .where(other.document_id == Document.id)
            .correlate(Document)
            .scalar_subquery()
        )
        rows = self.db.execute(
            select(
                DocumentChunk.id, Document.key, DocumentVersion.number, DocumentChunk.page,
                DocumentChunk.paragraph, DocumentChunk.text, (1 - distance).label("score"),
            )
            .join(DocumentVersion, DocumentVersion.document_id == Document.id)
            .join(DocumentChunk, DocumentChunk.version_id == DocumentVersion.id)
            .join(ChunkEmbedding, ChunkEmbedding.chunk_id == DocumentChunk.id)
            .where(
                Document.company_id == company_id,
                DocumentVersion.number == current_number,
                ChunkEmbedding.model == self.embedder.model,
            )
            .order_by(distance, DocumentChunk.id)
            .limit(limit)
        )
        return [SearchHit(*row) for row in rows]
