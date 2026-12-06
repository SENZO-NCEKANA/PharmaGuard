"""
Product API endpoints.
"""

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)
from app.tasks.index_tasks import rebuild_product_index
from app.tasks.task_runner import submit_task

logger = logging.getLogger(__name__)

router = APIRouter()


def _rebuild_search_index() -> None:
    """Rebuild the search index in the background, after a product has been saved."""
    try:
        submit_task(rebuild_product_index)
    except Exception:
        # Not fatal: the product is saved, and a scheduled job rebuilds the index.
        logger.warning("Could not start the search index rebuild", exc_info=True)


@router.get("/search", summary="Semantic product search")
def search_products(
    q: str,
    top_k: int = 10,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """
    Semantic search over registered products using FAISS + sentence-transformers.
    Falls back to SQL ILIKE when the vector index has not been built yet.
    """
    from app.vector.product_index import get_product_index

    index = get_product_index()
    if index and index.is_loaded:
        results = index.search(q, top_k)
        return {
            "query": q,
            "results": results,
            "index_size": index.size,
            "fallback": False,
        }

    # Graceful fallback — SQL ILIKE until the index is built
    rows = db.query(Product).filter(Product.product_name.ilike(f"%{q}%")).limit(top_k).all()
    results = [
        {
            "score": None,
            "product": {
                "id": str(r.id),
                "product_name": r.product_name,
                "active_ingredient": r.active_ingredient,
                "strength": r.strength,
                "manufacturer": r.manufacturer,
            },
        }
        for r in rows
    ]
    return {"query": q, "results": results, "index_size": 0, "fallback": True}


@router.get("/", response_model=ProductListResponse)
def list_products(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """List all products with pagination."""
    total = db.query(Product).count()
    products = db.query(Product).offset(skip).limit(limit).all()
    return ProductListResponse(
        items=products,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        pages=(total + limit - 1) // limit,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    """Get a specific product by ID."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
    return product


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
):
    """Create a new product and queue a vector index rebuild."""
    if product_data.registration_number:
        existing = (
            db.query(Product)
            .filter(Product.registration_number == product_data.registration_number)
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product with this registration number already exists",
            )

    product = Product(**product_data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)

    _rebuild_search_index()
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
):
    """Update an existing product and queue a vector index rebuild."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )

    update_data = product_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    _rebuild_search_index()
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: UUID, db: Session = Depends(get_db)):
    """Delete a product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
    db.delete(product)
    db.commit()
