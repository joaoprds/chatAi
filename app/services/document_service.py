from hashlib import sha256

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.domain.document_parser import parse_document
from app.models import ChunkEmbedding, Document, DocumentChunk, DocumentVersion


class DocumentService:
    """The caller owns the transaction: commit to publish, roll back to discard."""

    def __init__(self, db: Session):
        self.db = db

    def ingest(
        self, company_id: int, key: str, source: str, raw: bytes,
    ) -> tuple[DocumentVersion, bool]:
        """Return the current version and whether this call created it."""
        if not key.strip():
            raise ValueError("Document key must not be blank.")

        # 1. Validate everything before touching the database.
        passages = parse_document(raw)
        digest = sha256(raw).hexdigest()

        # 2. Create or lock the identity in one statement, so a concurrent deletion
        # cannot remove it in between. The lock lasts until the transaction ends.
        document_id = self.db.execute(
            insert(Document)
            .values(company_id=company_id, key=key)
            .on_conflict_do_update(constraint="uq_documents_company_key", set_={"key": key})
            .returning(Document.id)
        ).scalar_one()

        # 3. Compare only with the current version. Returning to old content is a change.
        current = self.get_version(company_id, key)
        if current is not None and current.digest == digest:
            return current, False

        # 4. Append the next version with its chunks.
        version = DocumentVersion(
            document_id=document_id,
            number=current.number + 1 if current else 1,
            source=source,
            digest=digest,
            chunks=[DocumentChunk(**passage._asdict()) for passage in passages],
        )
        self.db.add(version)
        self.db.flush()
        return version, True

    def get_version(
        self, company_id: int, key: str, number: int | None = None,
    ) -> DocumentVersion | None:
        """Return the requested version, or the current one when number is omitted."""
        statement = (
            select(DocumentVersion)
            .join(Document, Document.id == DocumentVersion.document_id)
            .where(Document.company_id == company_id, Document.key == key)
        )
        if number is not None:
            statement = statement.where(DocumentVersion.number == number)
        return self.db.scalar(statement.order_by(DocumentVersion.number.desc()).limit(1))

    def delete(self, company_id: int, key: str) -> bool:
        """Erase the document with its whole history. Return False when it is missing."""
        document_id = self.db.scalar(
            select(Document.id)
            .where(Document.company_id == company_id, Document.key == key)
            .with_for_update()
        )
        if document_id is None:
            return False

        versions = select(DocumentVersion.id).where(DocumentVersion.document_id == document_id)
        chunks = select(DocumentChunk.id).where(DocumentChunk.version_id.in_(versions))
        self.db.execute(delete(ChunkEmbedding).where(ChunkEmbedding.chunk_id.in_(chunks)))
        self.db.execute(delete(DocumentChunk).where(DocumentChunk.version_id.in_(versions)))
        self.db.execute(delete(DocumentVersion).where(DocumentVersion.document_id == document_id))
        self.db.execute(delete(Document).where(Document.id == document_id))
        return True
