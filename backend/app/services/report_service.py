"""
CRUD helpers for persisting and retrieving analysis reports.

Every save function is designed to be called fire-and-forget inside a
try/except — a DB failure must never break the API response.
"""
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.analysis import AnalysisReport, PackagingReport, SimilarityReport

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# AnalysisReport (text analysis / entity extraction / comparison / classification)
# ---------------------------------------------------------------------------

def save_analysis_report(
    db: Session,
    report_type: str,
    input_text: str,
    result: Dict[str, Any],
    success: bool,
) -> AnalysisReport:
    row = AnalysisReport(
        report_type=report_type,
        input_text=input_text,
        result=result,
        success=success,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_analysis_reports(
    db: Session,
    report_type: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> List[AnalysisReport]:
    q = db.query(AnalysisReport)
    if report_type:
        q = q.filter(AnalysisReport.report_type == report_type)
    return q.order_by(AnalysisReport.created_at.desc()).offset(offset).limit(limit).all()


def count_analysis_reports(db: Session, report_type: Optional[str] = None) -> int:
    q = db.query(AnalysisReport)
    if report_type:
        q = q.filter(AnalysisReport.report_type == report_type)
    return q.count()


def get_analysis_report(db: Session, report_id: UUID) -> Optional[AnalysisReport]:
    return db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()


# ---------------------------------------------------------------------------
# SimilarityReport (LASA name similarity detection)
# ---------------------------------------------------------------------------

def save_similarity_report(
    db: Session,
    product_name: str,
    product_desc: str,
    response: Dict[str, Any],
) -> SimilarityReport:
    row = SimilarityReport(
        product_name=product_name,
        product_desc=product_desc,
        risk_level=response.get("risk_level"),
        similar_products=response.get("similar_products") or [],
        recommendations=response.get("recommendations") or [],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_similarity_reports(
    db: Session,
    limit: int = 50,
    offset: int = 0,
) -> List[SimilarityReport]:
    return (
        db.query(SimilarityReport)
        .order_by(SimilarityReport.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def count_similarity_reports(db: Session) -> int:
    return db.query(SimilarityReport).count()


def get_similarity_report(db: Session, report_id: UUID) -> Optional[SimilarityReport]:
    return db.query(SimilarityReport).filter(SimilarityReport.id == report_id).first()


# ---------------------------------------------------------------------------
# PackagingReport (OCR + visual similarity + compliance)
# ---------------------------------------------------------------------------

def save_packaging_report(
    db: Session,
    product1_name: str,
    product2_name: str,
    response: Dict[str, Any],
) -> PackagingReport:
    risk_score = response.get("risk_score") or {}
    risk_level = (
        risk_score.get("risk_level")
        if isinstance(risk_score, dict)
        else None
    )
    row = PackagingReport(
        product1_name=product1_name,
        product2_name=product2_name,
        ocr_result={
            "product1": _serialise(response.get("product1_ocr")),
            "product2": _serialise(response.get("product2_ocr")),
        },
        compliance_result={
            "product1": _serialise(response.get("product1_compliance")),
            "product2": _serialise(response.get("product2_compliance")),
        },
        visual_similarity=response.get("visual_similarity"),
        risk_score=risk_score,
        comparison=response.get("comparison"),
        risk_level=risk_level,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_packaging_reports(
    db: Session,
    limit: int = 50,
    offset: int = 0,
) -> List[PackagingReport]:
    return (
        db.query(PackagingReport)
        .order_by(PackagingReport.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def count_packaging_reports(db: Session) -> int:
    return db.query(PackagingReport).count()


def get_packaging_report(db: Session, report_id: UUID) -> Optional[PackagingReport]:
    return db.query(PackagingReport).filter(PackagingReport.id == report_id).first()


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _serialise(obj: Any) -> Any:
    """Convert Pydantic models or dataclasses to plain dicts for JSON storage."""
    if obj is None:
        return None
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "dict"):
        return obj.dict()
    return obj
