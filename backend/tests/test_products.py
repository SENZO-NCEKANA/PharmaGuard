"""The product endpoints."""

import threading

from app.models.product import Product
from app.tasks.index_tasks import rebuild_product_index


def test_list_sends_the_fields_that_the_page_reads(client, db):
    db.add(Product(product_name="Panado", active_ingredient="Paracetamol"))
    db.commit()

    body = client.get("/api/v1/products/", params={"limit": 10_000}).json()

    # ProductsResponse in frontend/src/lib/api.ts uses these names.
    assert set(body) == {"items", "total", "page", "page_size", "pages"}
    assert "Panado" in [product["product_name"] for product in body["items"]]


def test_adding_a_product_updates_search_when_redis_is_off(client, db, monkeypatch):
    rebuilt = threading.Event()
    monkeypatch.setattr(rebuild_product_index, "run", rebuilt.set)

    response = client.post("/api/v1/products/", json={"product_name": "Panado"})

    assert response.status_code == 201
    assert rebuilt.wait(timeout=5), "the search index was not rebuilt"
