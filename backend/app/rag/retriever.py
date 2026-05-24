"""
Thread-safe singleton retriever.

Lazy-initialises on first query: tries to load from disk, falls back to
building from scratch via the Gemini Embedding API. All exceptions are
caught and logged — the retriever never raises to the HTTP layer.
"""
import logging
import threading
from typing import Any, Dict, List

from app.rag.knowledge import KNOWLEDGE_CHUNKS
from app.rag.store import EmbeddingStore

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_store: EmbeddingStore | None = None
_init_attempted = False  # prevents infinite retry loops on repeated failures


def _get_store() -> EmbeddingStore | None:
    """Return the initialised store, building it if necessary (thread-safe)."""
    global _store, _init_attempted

    if _store is not None and _store.is_loaded:
        return _store

    with _lock:
        # Double-checked locking
        if _store is not None and _store.is_loaded:
            return _store
        if _init_attempted:
            return _store  # already failed once — don't retry

        _init_attempted = True
        try:
            from app.core.config import settings

            api_key = (settings.GEMINI_API_KEY or "").strip()
            if not api_key:
                logger.warning("RAG disabled: GEMINI_API_KEY not set")
                return None

            store = EmbeddingStore(
                embeddings_path=settings.RAG_EMBEDDINGS_PATH,
                metadata_path=settings.RAG_METADATA_PATH,
            )

            if store.load():
                _store = store
                return _store

            # Cache miss — build from knowledge chunks
            logger.info("RAG cache miss — building index from %d chunks …", len(KNOWLEDGE_CHUNKS))
            count = store.build(KNOWLEDGE_CHUNKS, api_key)
            logger.info("RAG index built: %d chunks embedded", count)
            _store = store
            return _store

        except Exception as exc:
            logger.error("RAG initialisation failed: %s", exc)
            return None


def _format_context(chunks: List[Dict[str, Any]]) -> str:
    if not chunks:
        return ""
    lines: List[str] = []
    for i, chunk in enumerate(chunks, 1):
        lines.append(f"[{i}] {chunk['title']}")
        lines.append(chunk["content"])
        lines.append("")
    return "\n".join(lines).strip()


def get_rag_context(query: str) -> str:
    """
    Return a formatted context block merging results from the built-in
    knowledge index and any uploaded regulatory documents.
    Returns an empty string if RAG is disabled or unavailable.
    """
    try:
        from app.core.config import settings
        from app.rag.document_store import get_document_store

        if not settings.RAG_ENABLED:
            return ""

        api_key = (settings.GEMINI_API_KEY or "").strip()
        if not api_key:
            return ""

        results: List[Dict[str, Any]] = []

        # Built-in knowledge chunks
        store = _get_store()
        if store is not None and store.is_loaded:
            results += store.query(query, api_key, top_k=settings.RAG_TOP_K)

        # Uploaded regulatory document chunks
        doc_store = get_document_store()
        if doc_store is not None and doc_store.is_loaded:
            results += doc_store.query(query, api_key, top_k=settings.RAG_TOP_K)

        if not results:
            return ""

        results.sort(key=lambda r: r.get("score", 0), reverse=True)
        top = results[: settings.RAG_TOP_K * 2]
        return _format_context(top)

    except Exception as exc:
        logger.warning("RAG context retrieval failed: %s", exc)
        return ""


def rebuild_knowledge_index() -> Dict[str, Any]:
    """
    Force a full re-embed of all knowledge chunks and reset the singleton.
    Returns stats dict. May raise on API/IO errors (caller handles).
    """
    global _store, _init_attempted

    from app.core.config import settings

    api_key = (settings.GEMINI_API_KEY or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set — cannot rebuild RAG index")

    store = EmbeddingStore(
        embeddings_path=settings.RAG_EMBEDDINGS_PATH,
        metadata_path=settings.RAG_METADATA_PATH,
    )
    count = store.build(KNOWLEDGE_CHUNKS, api_key)

    with _lock:
        _store = store
        _init_attempted = True  # mark as attempted so next query uses new store

    return {"chunks_embedded": count, "model": "models/text-embedding-004"}
