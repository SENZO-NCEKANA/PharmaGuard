"""
Embedding store: builds, persists, loads, and queries knowledge chunk embeddings.

Uses the Gemini Embedding API (google-generativeai, already installed) with
models/gemini-embedding-001. Embeddings are stored as a numpy .npy array alongside
a JSON metadata file so they survive server restarts.
"""
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

logger = logging.getLogger(__name__)

_EMBED_MODEL = "models/gemini-embedding-001"


def _cosine_similarity(query_vec: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """Return cosine similarity between query_vec (1-D) and each row of matrix."""
    query_norm = np.linalg.norm(query_vec)
    if query_norm == 0:
        return np.zeros(matrix.shape[0])
    matrix_norms = np.linalg.norm(matrix, axis=1)
    matrix_norms = np.where(matrix_norms == 0, 1e-10, matrix_norms)
    return (matrix @ query_vec) / (matrix_norms * query_norm)


def _embed_texts(texts: List[str], api_key: str, task_type: str) -> List[List[float]]:
    """Embed a list of texts using the Gemini Embedding API."""
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    embeddings: List[List[float]] = []
    for text in texts:
        result = genai.embed_content(
            model=_EMBED_MODEL,
            content=text,
            task_type=task_type,
        )
        embeddings.append(result["embedding"])
    return embeddings


class EmbeddingStore:
    def __init__(self, embeddings_path: str, metadata_path: str) -> None:
        self._emb_path = Path(embeddings_path)
        self._meta_path = Path(metadata_path)
        self._embeddings: Optional[np.ndarray] = None
        self._metadata: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Build (embed all chunks and save to disk)
    # ------------------------------------------------------------------

    def build(self, chunks: List[Dict[str, Any]], api_key: str) -> int:
        """Embed all chunks and persist to disk. Returns number of chunks embedded."""
        texts = [f"{c['title']}\n{c['content']}" for c in chunks]
        logger.info("Embedding %d knowledge chunks via Gemini API …", len(texts))
        raw = _embed_texts(texts, api_key, task_type="RETRIEVAL_DOCUMENT")

        self._embeddings = np.array(raw, dtype=np.float32)
        self._metadata = [
            {"id": c["id"], "title": c["title"], "content": c["content"], "tags": c.get("tags", [])}
            for c in chunks
        ]

        self._emb_path.parent.mkdir(parents=True, exist_ok=True)
        np.save(str(self._emb_path), self._embeddings)
        self._meta_path.write_text(
            json.dumps(self._metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        logger.info("RAG index saved: %d chunks at %s", len(chunks), self._emb_path)
        return len(chunks)

    # ------------------------------------------------------------------
    # Load (from disk)
    # ------------------------------------------------------------------

    def load(self) -> bool:
        """Load embeddings and metadata from disk. Returns True on success."""
        if not self._emb_path.exists() or not self._meta_path.exists():
            return False
        try:
            self._embeddings = np.load(str(self._emb_path))
            self._metadata = json.loads(self._meta_path.read_text(encoding="utf-8"))
            logger.info(
                "RAG index loaded: %d chunks from %s", len(self._metadata), self._emb_path
            )
            return True
        except Exception as exc:
            logger.warning("Failed to load RAG index: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def query(self, text: str, api_key: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Return the top_k most relevant chunks for the query text."""
        if self._embeddings is None or len(self._metadata) == 0:
            return []

        raw = _embed_texts([text], api_key, task_type="RETRIEVAL_QUERY")
        query_vec = np.array(raw[0], dtype=np.float32)
        scores = _cosine_similarity(query_vec, self._embeddings)
        top_indices = np.argsort(scores)[::-1][:top_k]

        results: List[Dict[str, Any]] = []
        for idx in top_indices:
            chunk = dict(self._metadata[idx])
            chunk["score"] = float(scores[idx])
            results.append(chunk)
        return results

    @property
    def is_loaded(self) -> bool:
        return self._embeddings is not None and len(self._metadata) > 0
