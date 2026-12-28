"""
A real Celery worker with a real Redis.

Skipped unless TEST_REDIS_URL is set, so that it never uses a Redis that holds
other data. GitHub sets it.
"""

import os
import subprocess
import sys

import pytest
from celery import Celery

REDIS_URL = os.environ.get("TEST_REDIS_URL")

pytestmark = pytest.mark.skipif(not REDIS_URL, reason="TEST_REDIS_URL is not set")


@pytest.fixture
def worker(monkeypatch):
    # Celery reads its address from the environment, both here and in the worker.
    monkeypatch.setenv("CELERY_BROKER_URL", REDIS_URL)
    monkeypatch.setenv("CELERY_RESULT_BACKEND", REDIS_URL)
    monkeypatch.setenv("GEMINI_API_KEY", "")
    process = subprocess.Popen(
        [sys.executable, "-m", "celery", "-A", "app.celery_app", "worker", "--pool=threads"]
    )
    yield
    process.terminate()
    process.wait(timeout=30)


def test_worker_runs_a_job_sent_through_redis(worker):
    result = Celery().send_task("rebuild_document_store").get(timeout=60)

    # This job needs no database. Without a Gemini key it only says that the key is
    # missing, which is enough to show that the worker ran it and sent an answer back.
    assert "GEMINI_API_KEY" in result["error"]
