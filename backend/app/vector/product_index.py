"""
Semantic product index — sentence-transformers + numpy cosine search.

Uses the same numpy pattern as app/rag/store.py. Vectors are L2-normalised so
a dot-product matrix multiply gives exact cosine similarities in <5ms for a
pharmaceutical catalog.

Public API:
    from app.vector.product_index import (
        get_product_index, invalidate_product_index
    )
    index = get_product_index()   # thread-safe singleton, loads on first call
    if index and index.is_loaded:
        results = index.search("Panado 500mg", top_k=10)
"""
import json
import logging
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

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


def _vec_path() -> Path:
    return Path(settings.FAISS_INDEX_PATH + "_vecs.npy")


def _meta_path() -> Path:
    return Path(settings.FAISS_INDEX_PATH + "_meta.json")


class ProductIndex:
    """Numpy-backed semantic product index (cosine similarity)."""

    def __init__(self) -> None:
        self._vecs: Optional[np.ndarray] = None   # shape (n, dim), float32
        self._meta: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        self._loaded = False

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self, products: List[Any]) -> int:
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

        vp = _vec_path()
        mp = _meta_path()
        vp.parent.mkdir(parents=True, exist_ok=True)
        np.save(str(vp), vecs)
        with open(str(mp), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False)

        with self._lock:
            self._vecs = vecs
            self._meta = meta
            self._loaded = True

        logger.info(
            "ProductIndex built: %d products, dim=%d",
            len(products), vecs.shape[1],
        )
        return len(products)

    # ------------------------------------------------------------------
    # Load from disk
    # ------------------------------------------------------------------

    def load(self) -> bool:
        vp = _vec_path()
        mp = _meta_path()
        if not vp.exists():
            logger.debug("ProductIndex: no vectors on disk at %s", vp)
            return False
        try:
            self._vecs = np.load(str(vp)).astype(np.float32)
            with open(str(mp), encoding="utf-8") as fh:
                self._meta = json.load(fh)
            self._loaded = True
            logger.info(
                "ProductIndex loaded: %d products", len(self._meta)
            )
            return True
        except Exception as exc:
            logger.warning("ProductIndex load failed: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Search — dot product on L2-normalised vecs = cosine similarity
    # ------------------------------------------------------------------

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        model = _get_sentence_model()
        q_vec = model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        ).astype(np.float32)[0]

        scores = self._vecs.dot(q_vec)       # (n,) cosine similarities
        k = min(top_k, len(scores))
        top_idx = np.argpartition(scores, -k)[-k:]
        top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]

        return [
            {"score": round(float(scores[i]), 4), "product": self._meta[i]}
            for i in top_idx
        ]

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

_instance: Optional[ProductIndex] = None
_singleton_lock = threading.Lock()
_init_attempted = False


def get_product_index() -> Optional[ProductIndex]:
    """
    Return the loaded ProductIndex singleton, or None if the index has not
    been built yet (triggers a graceful SQL fallback in the search endpoint).
    """
    global _instance, _init_attempted

    if _instance is not None and _instance.is_loaded:
        return _instance

    with _singleton_lock:
        if _instance is not None and _instance.is_loaded:
            return _instance
        if _init_attempted:
            return _instance
        _init_attempted = True
        inst = ProductIndex()
        if inst.load():
            _instance = inst

    return _instance


def invalidate_product_index() -> None:
    """Reset the singleton so the next search reloads from disk."""
    global _instance, _init_attempted
    with _singleton_lock:
        _instance = None
        _init_attempted = False
    logger.debug("ProductIndex singleton invalidated")
