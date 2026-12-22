from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.domain.document_parser import parse_document
from app.models import Document, DocumentChunk, DocumentVersion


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

        # 2. Create the identity if needed, then lock it until the transaction ends.
        self.db.execute(
            insert(Document)
            .values(company_id=company_id, key=key)
            .on_conflict_do_nothing(constraint="uq_documents_company_key")
        )
        document = self.db.scalars(
            select(Document)
            .where(Document.company_id == company_id, Document.key == key)
            .with_for_update()
        ).one()

        # 3. Compare only with the current version. Returning to old content is a change.
        current = self.get_version(company_id, key)
        if current is not None and current.digest == digest:
            return current, False

        # 4. Append the next version with its chunks.
        version = DocumentVersion(
            document_id=document.id,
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
