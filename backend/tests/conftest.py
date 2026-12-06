"""
Shared set-up for the backend tests.

Redis is off in every test: Celery is pointed at a port where nothing listens.
The tests need PostgreSQL (DATABASE_URL), but they roll back what they change.
"""

import os
import time

# These must be set before the app is imported, because it reads them once.
os.environ["CELERY_BROKER_URL"] = "redis://127.0.0.1:1/0"
os.environ["CELERY_RESULT_BACKEND"] = "redis://127.0.0.1:1/0"
os.environ["DEMO_MODE"] = "true"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.base import Base, engine, get_db
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db():
    """The database session that the API uses. Its changes are rolled back."""
    Base.metadata.create_all(bind=engine)
    with engine.connect() as connection:
        transaction = connection.begin()
        session = Session(bind=connection, join_transaction_mode="create_savepoint")
        app.dependency_overrides[get_db] = lambda: session
        yield session
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()


@pytest.fixture
def wait_for_job(client):
    """Return a function that polls a job, as the web page does, until it ends."""

    def wait(task_id, timeout=5.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            response = client.get(f"/api/v1/analysis/tasks/{task_id}")
            assert response.status_code == 200, response.text
            job = response.json()
            if job["status"] in ("SUCCESS", "FAILURE"):
                return job
            time.sleep(0.05)
        raise AssertionError(f"Job {task_id} did not finish in {timeout} seconds")

    return wait
