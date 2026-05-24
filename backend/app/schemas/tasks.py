"""
Pydantic schemas for async task submission and status polling.
"""

from typing import Any

from pydantic import BaseModel


class TaskSubmittedResponse(BaseModel):
    """Returned immediately (HTTP 202) when a task is queued."""

    task_id: str
    status: str  # always "pending" at submission time
    message: str


class TaskStatusResponse(BaseModel):
    """Returned by GET /analysis/tasks/{task_id}."""

    task_id: str
    status: str  # PENDING | STARTED | SUCCESS | FAILURE | RETRY
    result: dict[str, Any] | None = None  # populated on SUCCESS
    error: str | None = None  # populated on FAILURE
