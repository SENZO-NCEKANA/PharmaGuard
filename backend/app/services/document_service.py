"""
Regulatory document ingestion service.

Supports PDF (via pypdf) and plain text files. Documents are chunked into
~400-word windows with 80-word overlap, then saved as JSON to DOCUMENTS_DIR.
A central index.json tracks all documents for listing and deletion.
"""
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from app.core.config import settings

logger = logging.getLogger(__name__)

_DOCS_DIR = Path(settings.DOCUMENTS_DIR)
_INDEX_FILE = _DOCS_DIR / "index.json"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _slug(filename: str) -> str:
    name = Path(filename).stem
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _ensure_dirs() -> None:
    _DOCS_DIR.mkdir(parents=True, exist_ok=True)


def _load_index() -> Dict[str, Any]:
    if not _INDEX_FILE.exists():
        return {}
    try:
        return json.loads(_INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_index(index: Dict[str, Any]) -> None:
    _ensure_dirs()
    _INDEX_FILE.write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _extract_text(file_bytes: bytes, content_type: str, filename: str) -> str:
    """Extract plain text from PDF or TXT bytes."""
    ct = (content_type or "").lower()
    fn = (filename or "").lower()

    if ct == "application/pdf" or fn.endswith(".pdf"):
        try:
            import io
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(file_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages)
        except Exception as exc:
            raise ValueError(f"PDF extraction failed: {exc}") from exc


    if ct in ("text/plain", "text/csv") or fn.endswith((".txt", ".csv", ".md")):
        try:
            return file_bytes.decode("utf-8", errors="replace")
        except Exception as exc:
            raise ValueError(f"Text decode failed: {exc}") from exc

    raise ValueError(
        f"Unsupported file type '{content_type}' / '{filename}'. "
        "Upload PDF or plain-text (.txt) files."
    )


def _chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> List[str]:
    """Split text into chunks of ~chunk_size words with overlap."""
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_size - overlap)
    chunks: List[str] = []
    i = 0
    while i < len(words):
        chunk_words = words[i: i + chunk_size]
        chunks.append(" ".join(chunk_words))
        i += step
    return chunks


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def ingest_document(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    title: Optional[str] = None,
    category: str = "general",
) -> Dict[str, Any]:
    """
    Extract text, chunk it, save chunks + index entry to disk.
    Returns {"doc_id", "chunks", "filename"}.
    """
    text = _extract_text(file_bytes, content_type, filename)
    raw_chunks = _chunk_text(text, chunk_size=400, overlap=80)
    if not raw_chunks:
        raise ValueError("Document appears to be empty after text extraction.")

    doc_id = f"doc_{uuid4().hex[:8]}"
    display_title = title or Path(filename).stem
    slug = _slug(filename)

    doc_chunks = [
        {
            "id": f"{doc_id}_chunk_{i}",
            "title": f"{display_title} — Part {i + 1}",
            "content": chunk,
            "tags": ["document", category, slug],
            "source_doc": filename,
            "doc_id": doc_id,
        }
        for i, chunk in enumerate(raw_chunks)
    ]

    _ensure_dirs()
    doc_file = _DOCS_DIR / f"{doc_id}.json"
    doc_file.write_text(
        json.dumps(doc_chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    index = _load_index()
    index[doc_id] = {
        "filename": filename,
        "title": display_title,
        "category": category,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "chunk_count": len(doc_chunks),
    }
    _save_index(index)

    logger.info("Ingested document %s: %d chunks", doc_id, len(doc_chunks))
    return {"doc_id": doc_id, "chunks": len(doc_chunks), "filename": filename}


def list_documents() -> List[Dict[str, Any]]:
    """Return all documents from the index."""
    index = _load_index()
    return [{"doc_id": doc_id, **meta} for doc_id, meta in index.items()]


def delete_document(doc_id: str) -> bool:
    """Remove a document's chunks file and index entry. Returns True if found."""
    index = _load_index()
    if doc_id not in index:
        return False

    doc_file = _DOCS_DIR / f"{doc_id}.json"
    if doc_file.exists():
        doc_file.unlink()

    del index[doc_id]
    _save_index(index)
    logger.info("Deleted document %s", doc_id)
    return True


def get_all_document_chunks() -> List[Dict[str, Any]]:
    """Return all chunks from all ingested documents (for re-embedding)."""
    index = _load_index()
    all_chunks: List[Dict[str, Any]] = []
    for doc_id in index:
        doc_file = _DOCS_DIR / f"{doc_id}.json"
        if not doc_file.exists():
            logger.warning("Missing chunk file for %s — skipping", doc_id)
            continue
        try:
            chunks = json.loads(doc_file.read_text(encoding="utf-8"))
            all_chunks.extend(chunks)
        except Exception as exc:
            logger.warning("Could not load chunks for %s: %s", doc_id, exc)
    return all_chunks
