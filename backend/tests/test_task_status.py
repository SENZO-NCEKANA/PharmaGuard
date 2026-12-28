"""Asking for the result of a background job when Redis is off."""

from app.tasks.task_runner import submit_local


def test_result_is_returned_when_redis_is_off(wait_for_job):
    task_id = submit_local(lambda: {"risk_level": "high"})

    job = wait_for_job(task_id)

    assert job["status"] == "SUCCESS"
    assert job["result"] == {"risk_level": "high"}


def test_queued_job_gives_a_clear_message_when_redis_is_off(client):
    # This server did not run the job itself, so only Redis could know its status.
    response = client.get("/api/v1/analysis/tasks/sent-to-a-worker")

    assert response.status_code == 503
    assert "Redis" in response.json()["detail"]
