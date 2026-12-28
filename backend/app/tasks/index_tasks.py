"""
Celery tasks for rebuilding the product search index and the document store.

Triggered:
  - Automatically when a product is created or updated
  - Manually via POST /monitoring/trigger/rebuild_product_index
  - Weekly on Saturday 01:00 UTC (Celery Beat schedule in celery_app.py)
"""

import logging
from typing import Any

from sqlalchemy import text

from app.celery_app import celery_app

logger = logging.getLogger(__name__)

# Identifies the PostgreSQL lock below. Any number that nothing else uses will do.
_REBUILD_LOCK = 7_001


def _get_db():
    from app.db.base import SessionLocal

    return SessionLocal()


@celery_app.task(name="rebuild_product_index", bind=True)
def rebuild_product_index(self) -> dict[str, Any]:
    """
    Encode all registered products with SentenceTransformer and save the
    search index to disk. The web server loads it on the next search.
    """
    from app.models.product import Product
    from app.vector.product_index import ProductIndex

    db = _get_db()
    try:
        # Rebuilds take turns, whichever process runs them. Otherwise one that read
        # the products before a new one was added could finish last and leave it out.
        db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": _REBUILD_LOCK})
        products = db.query(Product).all()
        if not products:
            logger.info("rebuild_product_index: no products in DB — skipping index build")
            return {"success": True, "products_indexed": 0, "message": "No products to index"}

        idx = ProductIndex()
        count = idx.build(products)

        logger.info("rebuild_product_index complete: %d products indexed", count)
        return {"success": True, "products_indexed": count}

    except Exception as exc:
        logger.exception("rebuild_product_index failed")
        return {"success": False, "error": str(exc)}
    finally:
        db.close()


@celery_app.task(name="rebuild_document_store", bind=True)
def rebuild_document_store_task(self) -> dict[str, Any]:
    """
    Re-embed all ingested regulatory document chunks via Gemini and persist
    the index to disk. Triggered after every document upload or deletion.
    """
    try:
        from app.rag.document_store import rebuild_document_store

        count = rebuild_document_store()
        logger.info("rebuild_document_store complete: %d chunks indexed", count)
        return {"success": True, "chunks_indexed": count}
    except Exception as exc:
        logger.exception("rebuild_document_store failed")
        return {"success": False, "error": str(exc)}
