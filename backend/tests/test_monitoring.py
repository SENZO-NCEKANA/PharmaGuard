"""Starting a scheduled job by hand from the dashboard."""

from app.tasks.scheduled_tasks import nightly_duplicate_scan


def test_scheduled_job_can_be_started_when_redis_is_off(client, wait_for_job, monkeypatch):
    monkeypatch.setattr(nightly_duplicate_scan, "run", lambda: {"products_scanned": 2})

    response = client.post("/api/v1/monitoring/trigger/nightly_duplicate_scan")

    assert response.status_code == 202
    job = wait_for_job(response.json()["task_id"])
    assert job["result"] == {"products_scanned": 2}
