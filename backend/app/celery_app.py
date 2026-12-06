"""
Celery application instance — shared by the web app and worker processes.
"""

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings


class _CeleryConfig:
    broker_url = settings.CELERY_BROKER_URL
    result_backend = settings.CELERY_RESULT_BACKEND
    result_expires = 3600  # Redis TTL: 1 hour
    task_serializer = "json"
    result_serializer = "json"
    accept_content = ["json"]
    timezone = "UTC"
    enable_utc = True
    task_soft_time_limit = settings.CELERY_TASK_SOFT_TIME_LIMIT
    task_time_limit = settings.CELERY_TASK_TIME_LIMIT
    task_track_started = True  # enables STARTED state
    worker_prefetch_multiplier = 1  # one task at a time per worker slot


celery_app = Celery(
    "pharma_guard",
    # The files that define tasks. A worker imports them when it starts, and
    # rejects any task it has not imported.
    include=[
        "app.tasks.analysis_tasks",
        "app.tasks.index_tasks",
        "app.tasks.scheduled_tasks",
    ],
)
celery_app.config_from_object(_CeleryConfig)

# ---------------------------------------------------------------------------
# Celery Beat — recurring scheduled tasks
# ---------------------------------------------------------------------------
celery_app.conf.beat_schedule = {
    "nightly-duplicate-scan": {
        "task": "nightly_duplicate_scan",
        "schedule": crontab(hour=2, minute=0),  # 02:00 UTC daily
    },
    "nightly-digest-report": {
        "task": "nightly_digest_report",
        "schedule": crontab(hour=3, minute=0),  # 03:00 UTC daily
    },
    "weekly-high-risk-sweep": {
        "task": "weekly_high_risk_sweep",
        # 04:00 UTC Sunday
        "schedule": crontab(hour=4, minute=0, day_of_week=0),
    },
    "weekly-index-rebuild": {
        "task": "rebuild_product_index",
        # 01:00 UTC Saturday — fresh before Sunday sweep
        "schedule": crontab(hour=1, minute=0, day_of_week=6),
    },
}
