"""
ORM models for persisting analysis results.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID

from app.db.base import Base


class AnalysisReport(Base):
    """Persisted result for text-based analyses (text analysis, entity
    extraction, product comparison, product classification)."""

    __tablename__ = "analysis_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_type = Column(String(50), nullable=False, index=True)
    input_text = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    success = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class SimilarityReport(Base):
    """Persisted result for LASA name-similarity detection."""

    __tablename__ = "similarity_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_name = Column(String(255), nullable=False, index=True)
    product_desc = Column(Text, nullable=True)
    risk_level = Column(String(20), nullable=True, index=True)
    similar_products = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class PackagingReport(Base):
    """Persisted result for packaging image comparison."""

    __tablename__ = "packaging_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product1_name = Column(String(255), nullable=True)
    product2_name = Column(String(255), nullable=True)
    ocr_result = Column(JSON, nullable=True)
    compliance_result = Column(JSON, nullable=True)
    visual_similarity = Column(JSON, nullable=True)
    risk_score = Column(JSON, nullable=True)
    comparison = Column(Text, nullable=True)
    risk_level = Column(String(20), nullable=True, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
