"""
Starts background jobs, with a fallback for when Celery/Redis is unavailable.

submit_task() sends a job to a Celery worker if one is running. Otherwise the
job runs in a local ThreadPoolExecutor, and its result is stored in an
in-memory registry. The polling endpoint reads both through one interface.

Usage:
    from app.tasks.task_runner import submit_task

    task_id = submit_task(celery_task, *args)
"""

import logging
import threading
import time
import uuid
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="task_runner")
_registry: dict[str, Future] = {}
_registry_lock = threading.Lock()

# Broker availability is cached for 60 s to avoid pinging Redis on every request
_broker_available: bool | None = None
_broker_checked_at: float = 0.0
_broker_cache_ttl = 60.0
_broker_lock = threading.Lock()


def _check_celery() -> bool:
    """
    Return True only when BOTH Redis is reachable AND at least one Celery
    worker is active.  Checking Redis alone is not enough — if no worker
    is running, submitted tasks stay in PENDING forever.
    """
    try:
        import redis

        from app.celery_app import celery_app
        from app.core.config import settings

        # 1) Quick Redis ping
        r = redis.from_url(
            settings.CELERY_BROKER_URL,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        r.ping()

        # 2) Check that at least one worker is alive (1 s timeout)
        inspector = celery_app.control.inspect(timeout=1)
        workers = inspector.ping()
        if not workers:
            logger.warning(
                "Redis reachable but no Celery workers responded — " "using in-process fallback"
            )
            return False

        return True
    except Exception as exc:
        logger.debug("Celery check failed: %s", exc)
        return False


def is_celery_available() -> bool:
    """
    Return True if Celery is fully operational (broker reachable + worker alive).
    Result is cached for 60 seconds so every request doesn't pay the check cost.
    """
    global _broker_available, _broker_checked_at

    now = time.monotonic()
    if _broker_available is not None and now - _broker_checked_at < _broker_cache_ttl:
        return _broker_available

    with _broker_lock:
        if _broker_available is not None and now - _broker_checked_at < _broker_cache_ttl:
            return _broker_available
        result = _check_celery()
        _broker_available = result
        _broker_checked_at = now
        if result:
            logger.info("Celery fully available — using Celery workers")
        else:
            logger.info("Celery unavailable — using in-process fallback")
        return result


def submit_task(celery_task: Any, *args: Any) -> str:
    """
    Submit a task via Celery when a worker is available, otherwise run it in
    the local thread pool. Returns the task_id in both cases.
    """
    if is_celery_available():
        return celery_task.delay(*args).id
    return submit_local(celery_task.run, *args)


def submit_local(task_fn: Any, *args: Any) -> str:
    """
    Submit a task function to the local thread pool.
    Returns a task_id string compatible with get_local_status().
    """
    task_id = str(uuid.uuid4())
    future: Future = _executor.submit(task_fn, *args)
    with _registry_lock:
        _registry[task_id] = future
    logger.debug("Local task submitted: %s", task_id)
    return task_id


def is_local_task(task_id: str) -> bool:
    """Return True if this process runs (or ran) the task itself."""
    with _registry_lock:
        return task_id in _registry


def get_local_status(task_id: str) -> dict[str, Any]:
    """
    Return a status dict for a locally-submitted task.
    Keys mirror Celery AsyncResult: task_id, status, result, error.
    """
    with _registry_lock:
        future = _registry.get(task_id)

    if future is None:
        return {
            "task_id": task_id,
            "status": "PENDING",
            "result": None,
            "error": None,
        }

    if future.running():
        return {
            "task_id": task_id,
            "status": "STARTED",
            "result": None,
            "error": None,
        }

    if not future.done():
        return {
            "task_id": task_id,
            "status": "PENDING",
            "result": None,
            "error": None,
        }

    exc = future.exception()
    if exc is not None:
        return {
            "task_id": task_id,
            "status": "FAILURE",
            "result": None,
            "error": str(exc),
        }

    return {
        "task_id": task_id,
        "status": "SUCCESS",
        "result": future.result(),
        "error": None,
    }
