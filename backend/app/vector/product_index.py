"""
Semantic product index — sentence-transformers + numpy cosine search.

Uses the same numpy pattern as app/rag/store.py. Vectors are L2-normalised so
a dot-product matrix multiply gives exact cosine similarities in <5ms for a
pharmaceutical catalog.

Public API:
    from app.vector.product_index import get_product_index

    index = get_product_index()   # loads on first call, and again after a rebuild
    if index and index.is_loaded:
        results = index.search("Panado 500mg", top_k=10)
"""

import json
import logging
import os
import threading
from pathlib import Path
from typing import Any

import numpy as np

from app.core.config import settings
from app.nlp.similarity import _get_sentence_model

logger = logging.getLogger(__name__)


def _product_text(p: Any) -> str:
    parts = [p.product_name]
    if p.active_ingredient:
        parts.append(p.active_ingredient)
    if p.strength:
        parts.append(p.strength)
    if p.manufacturer:
        parts.append(p.manufacturer)
    return " ".join(parts)


def _index_path() -> Path:
    return Path(settings.FAISS_INDEX_PATH + ".npz")


class ProductIndex:
    """Numpy-backed semantic product index (cosine similarity)."""

    def __init__(self) -> None:
        self._vecs: np.ndarray | None = None  # shape (n, dim), float32
        self._meta: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._loaded = False

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self, products: list[Any]) -> int:
        if not products:
            logger.warning("ProductIndex.build: empty product list")
            return 0

        texts = [_product_text(p) for p in products]
        meta = [
            {
                "id": str(p.id),
                "product_name": p.product_name,
                "active_ingredient": p.active_ingredient,
                "strength": p.strength,
                "manufacturer": p.manufacturer,
            }
            for p in products
        ]

        model = _get_sentence_model()
        vecs = model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        ).astype(np.float32)

        # Save vectors and names in one file, under a temporary name, and then swap
        # it in. Another process can load the index at any moment, and must never
        # get half a file or names that don't match the vectors.
        path = _index_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        with open(tmp, "wb") as fh:
            np.savez(fh, vecs=vecs, meta=json.dumps(meta))
        os.replace(tmp, path)

        with self._lock:
            self._vecs = vecs
            self._meta = meta
            self._loaded = True

        logger.info(
            "ProductIndex built: %d products, dim=%d",
            len(products),
            vecs.shape[1],
        )
        return len(products)

    # ------------------------------------------------------------------
    # Load from disk
    # ------------------------------------------------------------------

    def load(self) -> bool:
        path = _index_path()
        if not path.exists():
            logger.debug("ProductIndex: no index on disk at %s", path)
            return False
        try:
            with np.load(path) as data:
                self._vecs = data["vecs"]
                self._meta = json.loads(str(data["meta"]))
            self._loaded = True
            logger.info("ProductIndex loaded: %d products", len(self._meta))
            return True
        except Exception as exc:
            logger.warning("ProductIndex load failed: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Search — dot product on L2-normalised vecs = cosine similarity
    # ------------------------------------------------------------------

    def search(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        model = _get_sentence_model()
        q_vec = model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        ).astype(np.float32)[0]

        scores = self._vecs.dot(q_vec)  # (n,) cosine similarities
        k = min(top_k, len(scores))
        top_idx = np.argpartition(scores, -k)[-k:]
        top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]

        return [{"score": round(float(scores[i]), 4), "product": self._meta[i]} for i in top_idx]

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def size(self) -> int:
        return len(self._meta)


# ---------------------------------------------------------------------------
# Thread-safe singleton
# ---------------------------------------------------------------------------

_instance: ProductIndex | None = None
_instance_version: tuple[int, int] | None = None
_singleton_lock = threading.Lock()


def _version_on_disk() -> tuple[int, int] | None:
    """Identify the index file that is on disk now, or None if there isn't one."""
    try:
        info = _index_path().stat()
    except FileNotFoundError:
        return None
    return info.st_ino, info.st_mtime_ns


def get_product_index() -> ProductIndex | None:
    """
    Return the loaded ProductIndex singleton, or None if the index has not
    been built yet (triggers a graceful SQL fallback in the search endpoint).

    The index stays in memory until the file on disk changes. The rebuild may run
    in a Celery worker, which is a separate process and can't update this one.
    """
    global _instance, _instance_version

    with _singleton_lock:
        version = _version_on_disk()
        if version is not None and version != _instance_version:
            index = ProductIndex()
            if index.load():
                _instance = index
                _instance_version = version
        return _instance
