from __future__ import annotations
"""
Document routes — CÓ logic xử lý thật ở gateway (theo quyết định của
mày): validate file type/size, lưu file vào object storage (S3/MinIO),
TRƯỚC khi forward task "index document" sang orchestrator. Orchestrator
chỉ nhận document_id + storage_path, không nhận raw file bytes — tránh
truyền file lớn qua nhiều service.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.logging import get_logger
from gateway.clients.orchestrator_client import OrchestratorClient, OrchestratorError, get_orchestrator_client

from .dependencies import get_current_actor
from .schemas import DocumentStatus, DocumentStatusResponse, DocumentUploadResponse

logger = get_logger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # .docx
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",  # .pptx
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # .xlsx
    "text/plain",
    "text/markdown",
    "text/csv",
}
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50MB


def _validate_document(file: UploadFile, size: int) -> None:
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {file.content_type}. "
                   f"Allowed: PDF, DOCX, PPTX, XLSX, TXT, MD, CSV",
        )

    if size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large: {size} bytes. Max: {MAX_FILE_SIZE_BYTES} bytes",
        )

    if size == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")


async def _store_file(file: UploadFile, document_id: uuid.UUID, content: bytes) -> str:
    """
    Lưu file lên object storage. TODO: chưa thấy file_service/ có nội
    dung thật — thay placeholder này bằng client thật của file_service
    (S3/MinIO) khi có. Hiện tại trả về storage_path giả định theo
    convention "documents/{document_id}/{filename}".
    """
    storage_path = f"documents/{document_id}/{file.filename}"
    logger.info("TODO: wire vào file_service thật — giả lập lưu %s (%d bytes) -> %s",
                file.filename, len(content), storage_path)
    return storage_path


@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile,
    notebook_id: str | None = None,
    current_actor=Depends(get_current_actor),
    db: AsyncSession = Depends(get_db),
    orchestrator: OrchestratorClient = Depends(get_orchestrator_client),
) -> DocumentUploadResponse:
    content = await file.read()
    _validate_document(file, len(content))

    document_id = uuid.uuid4()
    storage_path = await _store_file(file, document_id, content)

    try:
        await orchestrator.submit_task(
            agent_type="rag",
            payload={
                "action": "index_document",
                "document_id": str(document_id),
                "storage_path": storage_path,
                "filename": file.filename,
                "content_type": file.content_type,
                "notebook_id": notebook_id,
            },
            user_id=str(current_actor.id),
            org_id=str(getattr(current_actor, "org_id", None)) if getattr(current_actor, "org_id", None) else None,
        )
    except OrchestratorError as e:
        logger.error("failed to submit indexing task for document %s: %s", document_id, e)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Document uploaded but indexing could not be started. Try again later.",
        )

    return DocumentUploadResponse(
        document_id=document_id,
        filename=file.filename,
        status=DocumentStatus.PENDING,
        notebook_id=uuid.UUID(notebook_id) if notebook_id else None,
    )


@router.get("/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(
    document_id: str,
    current_actor=Depends(get_current_actor),
    orchestrator: OrchestratorClient = Depends(get_orchestrator_client),
) -> DocumentStatusResponse:
    # TODO: cần endpoint riêng ở orchestrator để query status theo
    # document_id (khác run_id) — hiện tại orchestrator_client chỉ có
    # get_run_status(run_id). Wire lại khi orchestrator có endpoint đó.
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Pending orchestrator endpoint for document status lookup",
    )