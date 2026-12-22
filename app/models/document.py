from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Document(Base):
    """Stable identity. The content lives in its versions."""

    __tablename__ = "documents"
    __table_args__ = (
        UniqueConstraint("company_id", "key", name="uq_documents_company_key"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    key: Mapped[str] = mapped_column(String(120), nullable=False)


class DocumentVersion(Base):
    """One received content. The service only inserts versions, never edits them."""

    __tablename__ = "document_versions"
    __table_args__ = (
        UniqueConstraint("document_id", "number", name="uq_document_versions_number"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"), nullable=False)
    number: Mapped[int] = mapped_column(nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False,
    )

    chunks: Mapped[list["DocumentChunk"]] = relationship(
        order_by="(DocumentChunk.page, DocumentChunk.paragraph)",
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    __table_args__ = (
        UniqueConstraint(
            "version_id", "page", "paragraph", name="uq_document_chunks_position",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("document_versions.id"), nullable=False,
    )
    page: Mapped[int] = mapped_column(nullable=False)
    paragraph: Mapped[int] = mapped_column(nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)


class ChunkEmbedding(Base):
    """Derived data: it can always be rebuilt from the chunk text."""

    __tablename__ = "chunk_embeddings"

    chunk_id: Mapped[int] = mapped_column(
        ForeignKey("document_chunks.id"), primary_key=True,
    )
    model: Mapped[str] = mapped_column(String(100), primary_key=True)
    vector: Mapped[list[float]] = mapped_column(Vector(1536), nullable=False)
