"""The jobs that a Celery worker can run."""

import subprocess
import sys

import pytest

from app.celery_app import celery_app

# What a worker does when it starts: it imports the files listed in celery_app.
LIST_TASKS_AS_A_WORKER = """
from app.celery_app import celery_app
celery_app.loader.import_default_modules()
print(*celery_app.tasks)
"""


@pytest.fixture(scope="module")
def worker_tasks():
    # A new Python process, because the tests have already imported the tasks here.
    output = subprocess.run(
        [sys.executable, "-c", LIST_TASKS_AS_A_WORKER], capture_output=True, text=True, check=True
    ).stdout
    return {name for name in output.split() if not name.startswith("celery.")}


def test_worker_knows_every_job(worker_tasks):
    assert worker_tasks == {
        "run_analyze_text",
        "run_classify_product",
        "run_compare_packaging",
        "run_compare_products",
        "run_detect_similarity",
        "run_extract_entities",
        "rebuild_document_store",
        "rebuild_product_index",
        "nightly_digest_report",
        "nightly_duplicate_scan",
        "weekly_high_risk_sweep",
    }


def test_worker_knows_every_scheduled_job(worker_tasks):
    scheduled = {job["task"] for job in celery_app.conf.beat_schedule.values()}

    assert scheduled <= worker_tasks
