"""
Document ingestion endpoints.

POST /documents/upload   — upload a PDF or TXT regulatory document
GET  /documents/         — list all ingested documents
DELETE /documents/{id}   — remove a document and queue an index rebuild
"""
import logging
from typing import Any, Dict

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.services.document_service import (
    delete_document,
    ingest_document,
    list_documents,
)

logger = logging.getLogger(__name__)

router = APIRouter()

_MAX_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post(
    "/upload",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload a regulatory document for AI grounding",
)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(None),
    category: str = Form("general"),
) -> Dict[str, Any]:
    """
    Accept a PDF or plain-text file, chunk it, persist to disk, and queue
    a background job to embed the chunks via Gemini. The AI assistant will
    retrieve from this document on the next chat request.
    """
    file_bytes = await file.read()
    if len(file_bytes) > _MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the 20 MB limit ({len(file_bytes) // 1024} KB received).",
        )
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    try:
        result = ingest_document(
            file_bytes=file_bytes,
            filename=file.filename or "upload",
            content_type=file.content_type or "",
            title=title,
            category=category,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    # Queue background embedding
    try:
        from app.celery_app import celery_app
        task = celery_app.send_task("rebuild_document_store")
        task_id = task.id
    except Exception as exc:
        logger.warning("Could not queue rebuild_document_store: %s", exc)
        task_id = None

    return {
        "doc_id": result["doc_id"],
        "filename": result["filename"],
        "chunk_count": result["chunks"],
        "status": "indexing",
        "task_id": task_id,
        "message": (
            "Document ingested. Embedding in background — "
            f"poll /analysis/tasks/{task_id} for completion."
            if task_id else
            "Document ingested. Embedding queue unavailable; trigger manually."
        ),
    }


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    summary="List all ingested regulatory documents",
)
def get_documents() -> Dict[str, Any]:
    """Return metadata for all uploaded documents."""
    docs = list_documents()
    return {"count": len(docs), "documents": docs}


@router.delete(
    "/{doc_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a regulatory document",
)
def remove_document(doc_id: str) -> Dict[str, Any]:
    """
    Remove the document's chunks from disk and queue an index rebuild so the
    AI no longer retrieves from the deleted document.
    """
    found = delete_document(doc_id)
    if not found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{doc_id}' not found.",
        )

    task_id = None
    try:
        from app.celery_app import celery_app
        task = celery_app.send_task("rebuild_document_store")
        task_id = task.id
    except Exception as exc:
        logger.warning("Could not queue rebuild_document_store after delete: %s", exc)

    return {
        "doc_id": doc_id,
        "deleted": True,
        "task_id": task_id,
        "message": "Document deleted. Index will be rebuilt in the background.",
    }
