"""
Pydantic schemas for async task submission and status polling.
"""
from typing import Any, Dict, Optional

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
    result: Optional[Dict[str, Any]] = None  # populated on SUCCESS
    error: Optional[str] = None              # populated on FAILURE
