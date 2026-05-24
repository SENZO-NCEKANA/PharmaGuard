"""
Document embedding store — thin wrapper around EmbeddingStore for uploaded
regulatory documents. Keeps its own separate .npy / .json files so it never
overwrites the built-in knowledge index.

Public API:
    from app.rag.document_store import (
        get_document_store, invalidate_document_store, rebuild_document_store
    )
"""
import logging
import threading
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.rag.store import EmbeddingStore

logger = logging.getLogger(__name__)

_DOC_STORE_PATH = Path(settings.RAG_EMBEDDINGS_PATH).parent / "doc_embeddings.npy"
_DOC_META_PATH = Path(settings.RAG_METADATA_PATH).parent / "doc_metadata.json"

_instance: Optional[EmbeddingStore] = None
_lock = threading.Lock()
_init_attempted = False


def get_document_store() -> Optional[EmbeddingStore]:
    """Return the loaded document EmbeddingStore, or None if no docs indexed yet."""
    global _instance, _init_attempted

    if _instance is not None and _instance.is_loaded:
        return _instance

    with _lock:
        if _instance is not None and _instance.is_loaded:
            return _instance
        if _init_attempted:
            return _instance

        _init_attempted = True
        store = EmbeddingStore(str(_DOC_STORE_PATH), str(_DOC_META_PATH))
        if store.load():
            _instance = store
            logger.info("Document store loaded from disk")
        else:
            logger.debug("Document store: no index on disk yet")

    return _instance


def invalidate_document_store() -> None:
    """Reset the singleton so the next query reloads from disk."""
    global _instance, _init_attempted
    with _lock:
        _instance = None
        _init_attempted = False
    logger.debug("Document store singleton invalidated")


def rebuild_document_store() -> int:
    """
    Re-embed all ingested document chunks via Gemini and persist to disk.
    Resets the singleton so the next query picks up the new index.
    Returns number of chunks embedded (0 if no documents ingested).
    """
    from app.services.document_service import get_all_document_chunks

    api_key = (settings.GEMINI_API_KEY or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set — cannot embed document chunks")

    chunks = get_all_document_chunks()
    if not chunks:
        logger.info("rebuild_document_store: no document chunks to index")
        invalidate_document_store()
        return 0

    store = EmbeddingStore(str(_DOC_STORE_PATH), str(_DOC_META_PATH))
    count = store.build(chunks, api_key)

    global _instance, _init_attempted
    with _lock:
        _instance = store
        _init_attempted = True

    logger.info("Document store rebuilt: %d chunks indexed", count)
    return count
