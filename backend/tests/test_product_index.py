"""The search index, when a Celery worker rebuilds it."""

from types import SimpleNamespace
from uuid import uuid4

import numpy as np

from app.vector import product_index


class FakeModel:
    """Stands in for the language model, so that the test is fast and offline."""

    def encode(self, texts, **kwargs):
        return np.eye(len(texts), 8)


def product(name):
    return SimpleNamespace(
        id=uuid4(), product_name=name, active_ingredient=None, strength=None, manufacturer=None
    )


def test_search_notices_an_index_that_a_worker_rebuilt(tmp_path, monkeypatch):
    monkeypatch.setattr(product_index.settings, "FAISS_INDEX_PATH", str(tmp_path / "index"))
    monkeypatch.setattr(product_index, "_get_sentence_model", FakeModel)

    product_index.ProductIndex().build([product("Panado")])
    assert product_index.get_product_index().size == 1

    # A worker is another process. All it shares with the server is the file on disk.
    product_index.ProductIndex().build([product("Panado"), product("Aspirin")])
    assert product_index.get_product_index().size == 2
