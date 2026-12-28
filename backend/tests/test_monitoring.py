"""Scheduled jobs: starting one by hand, and what the scan reports."""

from app.models.product import Product
from app.nlp import similarity
from app.tasks import scheduled_tasks
from app.tasks.scheduled_tasks import nightly_duplicate_scan


def test_scheduled_job_can_be_started_when_redis_is_off(client, wait_for_job, monkeypatch):
    monkeypatch.setattr(nightly_duplicate_scan, "run", lambda: {"products_scanned": 2})

    response = client.post("/api/v1/monitoring/trigger/nightly_duplicate_scan")

    assert response.status_code == 202
    job = wait_for_job(response.json()["task_id"])
    assert job["result"] == {"products_scanned": 2}


def test_scan_reports_the_number_that_the_dashboard_shows(client, db, monkeypatch):
    # Every pair counts as high risk here, so the language model is not needed.
    score = {"combined_score": 90.0, "risk_level": "high"}
    monkeypatch.setattr(similarity, "compute_name_similarity", lambda *args, **kwargs: score)
    monkeypatch.setattr(scheduled_tasks, "_get_db", lambda: db)
    db.add(Product(product_name="Panado", active_ingredient="Paracetamol"))
    db.add(Product(product_name="Panadol", active_ingredient="Paracetamol"))
    db.commit()

    nightly_duplicate_scan.run()

    newest = client.get("/api/v1/monitoring/digest").json()["reports"][0]
    assert newest["report_type"] == "nightly_scan"
    assert newest["result"]["high_risk_count"] == newest["result"]["pairs_flagged"] > 0
