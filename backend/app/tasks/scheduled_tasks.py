"""
Celery Beat scheduled tasks for autonomous pharmaceutical monitoring.

Three recurring jobs:
  - nightly_duplicate_scan   (02:00 UTC daily)  — cross-compare all registered
                                                   products, flag LASA pairs
  - nightly_digest_report    (03:00 UTC daily)  — 24-hour activity summary
  - weekly_high_risk_sweep   (04:00 UTC Sunday) — 7-day high-risk consolidation

Each task creates its own DB session and closes it in a finally block.
Results are persisted via report_service and returned as dicts.
"""

import logging
from datetime import datetime, timedelta
from typing import Any

from app.celery_app import celery_app
from app.core.config import settings

logger = logging.getLogger(__name__)


def _get_db():
    from app.db.base import SessionLocal

    return SessionLocal()


# ---------------------------------------------------------------------------
# Task 1: Nightly duplicate / LASA detection scan
# ---------------------------------------------------------------------------


@celery_app.task(name="nightly_duplicate_scan", bind=True)
def nightly_duplicate_scan(self) -> dict[str, Any]:
    """
    Cross-compare every pair of registered products using NLP similarity.
    Pairs that exceed SCAN_SIMILARITY_THRESHOLD are saved as SimilarityReports.
    A scan summary is saved as an AnalysisReport (report_type="nightly_scan").
    """
    from app.models.product import Product
    from app.nlp.similarity import compute_name_similarity
    from app.risk.scorer import compute_risk_score
    from app.services.report_service import save_analysis_report, save_similarity_report

    db = _get_db()
    try:
        products = db.query(Product).all()
        threshold = settings.SCAN_SIMILARITY_THRESHOLD

        flagged_pairs: list[dict[str, Any]] = []
        high_count = 0
        medium_count = 0

        for i, a in enumerate(products):
            others: list[dict[str, str]] = []
            for b in products[i + 1 :]:
                a_text = f"{a.product_name} {a.active_ingredient or ''}"
                b_text = f"{b.product_name} {b.active_ingredient or ''}"
                nlp = compute_name_similarity(
                    a.product_name,
                    b.product_name,
                    text1=a_text,
                    text2=b_text,
                )
                score = nlp["combined_score"]
                if score < threshold:
                    continue

                risk = compute_risk_score(name_score=score)
                risk_level = nlp["risk_level"]
                if risk_level == "high":
                    high_count += 1
                elif risk_level == "medium":
                    medium_count += 1

                pair = {
                    "name": b.product_name,
                    "similarity_score": round(score, 1),
                    "overall_risk_score": risk["overall_score"],
                    "risk_level": risk_level,
                    "nlp_similarity": nlp,
                    "regulatory_flags": [],
                    "gemini_analysis": "",
                    "concerns": [],
                    "risk_explanation": risk["explanation"],
                }
                flagged_pairs.append({"product_a": a.product_name, "match": pair})
                others.append(pair)

            if others:
                recommendations = [
                    f"Found {len(others)} similar product(s) — review naming to avoid confusion."
                ]
                if any(p["risk_level"] == "high" for p in others):
                    recommendations.append(
                        "Consider an alternative product name before regulatory submission."
                    )
                save_similarity_report(
                    db,
                    product_name=a.product_name,
                    product_desc=a.active_ingredient or "",
                    response={
                        "success": True,
                        "similar_products": others,
                        "risk_level": max(
                            (p["risk_level"] for p in others),
                            key=lambda r: {"high": 2, "medium": 1, "low": 0}.get(r, 0),
                        ),
                        "recommendations": recommendations,
                        "error": None,
                    },
                )

        summary = {
            "products_scanned": len(products),
            "pairs_flagged": len(flagged_pairs),
            "high_risk_count": high_count,
            "medium_risk_count": medium_count,
            "low_risk_count": len(flagged_pairs) - high_count - medium_count,
            "scan_time_utc": datetime.utcnow().isoformat(),
        }
        save_analysis_report(
            db,
            report_type="nightly_scan",
            input_text="automated:nightly_duplicate_scan",
            result=summary,
            success=True,
        )
        logger.info(
            "nightly_duplicate_scan complete: %d products, %d pairs flagged",
            len(products),
            len(flagged_pairs),
        )
        return summary

    except Exception:
        logger.exception("nightly_duplicate_scan failed")
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 2: Nightly digest report (24-hour activity summary)
# ---------------------------------------------------------------------------


@celery_app.task(name="nightly_digest_report", bind=True)
def nightly_digest_report(self) -> dict[str, Any]:
    """
    Summarise all analysis activity from the past 24 hours.
    Saved as AnalysisReport (report_type="digest").
    """
    from app.models.analysis import AnalysisReport, SimilarityReport
    from app.services.report_service import save_analysis_report

    db = _get_db()
    try:
        cutoff = datetime.utcnow() - timedelta(hours=24)

        analysis_count = (
            db.query(AnalysisReport).filter(AnalysisReport.created_at >= cutoff).count()
        )
        similarity_count = (
            db.query(SimilarityReport).filter(SimilarityReport.created_at >= cutoff).count()
        )
        high_risk_rows = (
            db.query(SimilarityReport)
            .filter(
                SimilarityReport.created_at >= cutoff,
                SimilarityReport.risk_level == "high",
            )
            .all()
        )
        failed_analyses = (
            db.query(AnalysisReport)
            .filter(
                AnalysisReport.created_at >= cutoff,
                AnalysisReport.success.is_(False),
            )
            .count()
        )

        high_risk_items = [
            {
                "product_name": r.product_name,
                "risk_level": r.risk_level,
                "created_at": r.created_at.isoformat(),
            }
            for r in high_risk_rows
        ]

        digest = {
            "period_start_utc": cutoff.isoformat(),
            "period_end_utc": datetime.utcnow().isoformat(),
            "analysis_reports_created": analysis_count,
            "similarity_reports_created": similarity_count,
            "high_risk_detections": len(high_risk_items),
            "failed_analyses": failed_analyses,
            "high_risk_items": high_risk_items,
        }
        save_analysis_report(
            db,
            report_type="digest",
            input_text="automated:nightly_digest_report",
            result=digest,
            success=True,
        )
        logger.info(
            "nightly_digest_report: %d analysis, %d similarity, %d high-risk",
            analysis_count,
            similarity_count,
            len(high_risk_items),
        )
        return digest

    except Exception:
        logger.exception("nightly_digest_report failed")
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 3: Weekly high-risk sweep (7-day consolidation)
# ---------------------------------------------------------------------------


@celery_app.task(name="weekly_high_risk_sweep", bind=True)
def weekly_high_risk_sweep(self) -> dict[str, Any]:
    """
    Pull all high-risk SimilarityReports and failed AnalysisReports from the
    past 7 days.  Saved as AnalysisReport (report_type="weekly_sweep").
    """
    from app.models.analysis import AnalysisReport, SimilarityReport
    from app.services.report_service import save_analysis_report

    db = _get_db()
    try:
        cutoff = datetime.utcnow() - timedelta(days=7)

        high_risk_rows = (
            db.query(SimilarityReport)
            .filter(
                SimilarityReport.created_at >= cutoff,
                SimilarityReport.risk_level == "high",
            )
            .order_by(SimilarityReport.created_at.desc())
            .all()
        )
        medium_risk_rows = (
            db.query(SimilarityReport)
            .filter(
                SimilarityReport.created_at >= cutoff,
                SimilarityReport.risk_level == "medium",
            )
            .count()
        )
        failed_analyses = (
            db.query(AnalysisReport)
            .filter(
                AnalysisReport.created_at >= cutoff,
                AnalysisReport.success.is_(False),
            )
            .count()
        )

        high_risk_summary = [
            {
                "product_name": r.product_name,
                "risk_level": r.risk_level,
                "similar_products_count": (
                    len(r.similar_products) if isinstance(r.similar_products, list) else 0
                ),
                "created_at": r.created_at.isoformat(),
            }
            for r in high_risk_rows
        ]

        sweep = {
            "period_start_utc": cutoff.isoformat(),
            "period_end_utc": datetime.utcnow().isoformat(),
            "high_risk_similarity_reports": len(high_risk_rows),
            "medium_risk_similarity_reports": medium_risk_rows,
            "failed_analyses": failed_analyses,
            "high_risk_products": high_risk_summary,
            "action_required": len(high_risk_rows) > 0,
        }
        save_analysis_report(
            db,
            report_type="weekly_sweep",
            input_text="automated:weekly_high_risk_sweep",
            result=sweep,
            success=True,
        )
        logger.info(
            "weekly_high_risk_sweep: %d high-risk, %d medium-risk over 7 days",
            len(high_risk_rows),
            medium_risk_rows,
        )
        return sweep

    except Exception:
        logger.exception("weekly_high_risk_sweep failed")
        raise
    finally:
        db.close()
