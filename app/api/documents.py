import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ai.client import get_embedder
from app.ai.embeddings import Embedder
from app.ai.gateway import GatewayError
from app.api.deps import get_db
from app.models import Company
from app.schemas.document import DocumentImportResponse, DocumentVersionResponse
from app.services.document_service import DocumentService
from app.services.retrieval_service import RetrievalService


logger = logging.getLogger(__name__)

MAX_BYTES = 1_000_000

router = APIRouter(
    prefix="/companies/{company_id}/documents/{key}",
    tags=["Documents"],
)

Key = Annotated[str, Path(max_length=120, pattern=r"^[a-z0-9][a-z0-9_-]*$")]


async def read_body(request: Request) -> bytes:
    """Keep the exact bytes for the hash and stop reading oversized uploads."""
    body = bytearray()
    async for part in request.stream():
        body += part
        if len(body) > MAX_BYTES:
            raise HTTPException(status_code=413, detail="Document is too large.")
    return bytes(body)


@router.put(
    "",
    response_model=DocumentImportResponse,
    responses={201: {"model": DocumentImportResponse, "description": "New version created"}},
    openapi_extra={"requestBody": {"required": True, "content": {"application/json": {
        "schema": {
            "type": "object",
            "required": ["pages"],
            "properties": {"pages": {"type": "array", "items": {"type": "string"}}},
        },
    }}}},
)
def import_document(
    company_id: int,
    key: Key,
    response: Response,
    source: Annotated[str, Query(min_length=1, max_length=255, pattern=r"^[^\x00]*$")],
    raw: bytes = Depends(read_body),
    db: Session = Depends(get_db),
    embedder: Embedder = Depends(get_embedder),
):
    if db.get(Company, company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    try:
        version, created = DocumentService(db).ingest(company_id, key, source, raw)
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid document.") from None
    db.commit()
    if created:
        response.status_code = status.HTTP_201_CREATED
    result = DocumentImportResponse.model_validate(version)

    # The document is already saved. A provider failure must not lose it.
    try:
        RetrievalService(db, embedder).index(company_id, key)
        db.commit()
        result.indexed = True
    except (GatewayError, IntegrityError, ValueError) as exc:
        # The last two happen when the document is deleted during indexing.
        db.rollback()
        logger.warning("Document indexing failed: %s", type(exc).__name__)
    return result


@router.get("", response_model=DocumentVersionResponse)
def get_document(
    company_id: int,
    key: Key,
    version: Annotated[int | None, Query(ge=1, le=2_147_483_647)] = None,
    db: Session = Depends(get_db),
):
    found = DocumentService(db).get_version(company_id, key, version)
    if found is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return found


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(company_id: int, key: Key, db: Session = Depends(get_db)):
    if not DocumentService(db).delete(company_id, key):
        raise HTTPException(status_code=404, detail="Document not found.")
    db.commit()
