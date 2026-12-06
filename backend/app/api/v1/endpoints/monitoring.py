"""
Monitoring endpoints for scheduled pharmaceutical surveillance.

GET  /monitoring/schedule          — list all Beat jobs with cron expression
POST /monitoring/trigger/{name}    — manually fire a scheduled task immediately
GET  /monitoring/digest            — latest automated report rows from DB
"""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.services.report_service import get_analysis_reports
from app.tasks.index_tasks import rebuild_document_store_task, rebuild_product_index
from app.tasks.scheduled_tasks import (
    nightly_digest_report,
    nightly_duplicate_scan,
    weekly_high_risk_sweep,
)
from app.tasks.task_runner import submit_task

logger = logging.getLogger(__name__)

router = APIRouter()

# Tasks that can be started by hand, by name
_ALLOWED_TASKS = {
    "nightly_duplicate_scan": nightly_duplicate_scan,
    "nightly_digest_report": nightly_digest_report,
    "weekly_high_risk_sweep": weekly_high_risk_sweep,
    "rebuild_product_index": rebuild_product_index,
    "rebuild_document_store": rebuild_document_store_task,
}

_SCHEDULE_META = [
    {
        "task": "nightly_duplicate_scan",
        "cron": "0 2 * * *",
        "description": ("Cross-compare all registered products for LASA duplicates"),
    },
    {
        "task": "nightly_digest_report",
        "cron": "0 3 * * *",
        "description": ("24-hour activity digest — counts, high-risk detections, failures"),
    },
    {
        "task": "weekly_high_risk_sweep",
        "cron": "0 4 * * 0",
        "description": ("7-day high-risk consolidation report (runs Sunday 04:00 UTC)"),
    },
    {
        "task": "rebuild_product_index",
        "cron": "0 1 * * 6",
        "description": ("Rebuild FAISS product search index (Saturday 01:00 UTC)"),
    },
]


@router.get(
    "/schedule",
    status_code=status.HTTP_200_OK,
    summary="List scheduled Beat jobs",
)
def get_schedule() -> dict[str, Any]:
    """Return all configured Beat jobs with cron expression and description."""
    return {"timezone": "UTC", "jobs": _SCHEDULE_META}


@router.post(
    "/trigger/{task_name}",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Manually trigger a scheduled task",
)
def trigger_task(task_name: str) -> dict[str, Any]:
    """
    Immediately enqueue a named scheduled task.
    Allowed: nightly_duplicate_scan, nightly_digest_report,
    weekly_high_risk_sweep, rebuild_product_index.
    """
    if task_name not in _ALLOWED_TASKS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(f"Unknown task '{task_name}'. " f"Allowed: {sorted(_ALLOWED_TASKS)}"),
        )
    task_id = submit_task(_ALLOWED_TASKS[task_name])
    return {
        "task_id": task_id,
        "task_name": task_name,
        "status": "pending",
        "message": (f"{task_name} queued — " f"poll /analysis/tasks/{task_id} for result"),
    }


@router.get(
    "/digest",
    status_code=status.HTTP_200_OK,
    summary="Latest automated monitoring reports",
)
def get_digest(
    limit: int = 20,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """
    Return the most recent automated report rows:
    nightly_scan, digest, and weekly_sweep AnalysisReport entries.
    """
    automated_types = ["nightly_scan", "digest", "weekly_sweep"]
    all_rows = []
    for report_type in automated_types:
        rows = get_analysis_reports(db, report_type=report_type, limit=limit, offset=0)
        all_rows.extend(
            {
                "id": str(r.id),
                "report_type": r.report_type,
                "created_at": r.created_at.isoformat(),
                "success": r.success,
                "result": r.result,
            }
            for r in rows
        )

    all_rows.sort(key=lambda r: r["created_at"], reverse=True)
    return {"count": len(all_rows), "reports": all_rows[:limit]}
