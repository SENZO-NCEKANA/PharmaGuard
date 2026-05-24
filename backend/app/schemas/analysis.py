"""
Schemas for pharmaceutical text analysis using OpenAI.
"""

from typing import Any

from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    """Request schema for pharmaceutical text analysis."""

    text: str = Field(..., description="Pharmaceutical text to analyze")
    analysis_type: str | None = Field(
        "general", description="Type of analysis: general, safety, efficacy, or regulatory"
    )


class EntityExtractionRequest(BaseModel):
    """Request schema for pharmaceutical entity extraction."""

    text: str = Field(..., description="Text to extract entities from")


class ProductComparisonRequest(BaseModel):
    """Request schema for product comparison."""

    product1_name: str = Field(..., description="Name of first product")
    product1_description: str = Field(..., description="Description of first product")
    product2_name: str = Field(..., description="Name of second product")
    product2_description: str = Field(..., description="Description of second product")


class ProductClassificationRequest(BaseModel):
    """Request schema for product classification."""

    product_name: str = Field(..., description="Product name")
    product_description: str = Field(..., description="Product description")


class SimilarityDetectionRequest(BaseModel):
    """Request schema for similarity detection."""

    product_name: str = Field(..., description="Product name to check")
    product_description: str = Field(..., description="Product description")
    existing_products: list[dict[str, str]] = Field(
        ..., description="List of existing products with 'name' and 'description' keys"
    )


class AnalysisResponse(BaseModel):
    """Response schema for text analysis."""

    success: bool = Field(..., description="Whether the analysis was successful")
    analysis: str | None = Field(None, description="Analysis result")
    key_findings: list[str] | None = Field(None, description="Key findings from analysis")
    recommendations: list[str] | None = Field(None, description="Recommendations")
    error: str | None = Field(None, description="Error message if analysis failed")


class EntityExtractionResponse(BaseModel):
    """Response schema for entity extraction."""

    success: bool = Field(..., description="Whether extraction was successful")
    entities: dict[str, list[str]] | None = Field(
        None, description="Extracted entities by category"
    )
    error: str | None = Field(None, description="Error message if extraction failed")


class ComparisonResponse(BaseModel):
    """Response schema for product comparison."""

    success: bool = Field(..., description="Whether comparison was successful")
    comparison: str | None = Field(None, description="Detailed comparison")
    similarities: list[str] | None = Field(None, description="Key similarities")
    differences: list[str] | None = Field(None, description="Key differences")
    risk_assessment: str | None = Field(None, description="Risk assessment")
    error: str | None = Field(None, description="Error message if comparison failed")


class ClassificationResponse(BaseModel):
    """Response schema for product classification."""

    success: bool = Field(..., description="Whether classification was successful")
    category: str | None = Field(None, description="Product category")
    subcategory: str | None = Field(None, description="Product subcategory")
    therapeutic_area: str | None = Field(None, description="Therapeutic area")
    regulatory_class: str | None = Field(None, description="Regulatory classification")
    confidence: float | None = Field(None, description="Classification confidence score")
    error: str | None = Field(None, description="Error message if classification failed")


class SimilarityDetectionResponse(BaseModel):
    """Response schema for similarity detection."""

    success: bool = Field(..., description="Whether detection was successful")
    similar_products: list[dict[str, Any]] | None = Field(
        None, description="List of similar products with similarity scores"
    )
    risk_level: str | None = Field(None, description="Overall risk level")
    recommendations: list[str] | None = Field(None, description="Recommendations")
    error: str | None = Field(None, description="Error message if detection failed")


# ---------------------------------------------------------------------------
# Report persistence schemas
# ---------------------------------------------------------------------------


class AnalysisReportResponse(BaseModel):
    """Serialised row from analysis_reports table."""

    id: str
    report_type: str
    input_text: str | None = None
    result: dict[str, Any] | None = None
    success: bool
    created_at: str

    @classmethod
    def from_orm_row(cls, row: Any) -> "AnalysisReportResponse":
        return cls(
            id=str(row.id),
            report_type=row.report_type,
            input_text=row.input_text,
            result=row.result,
            success=row.success,
            created_at=row.created_at.isoformat(),
        )


class SimilarityReportResponse(BaseModel):
    """Serialised row from similarity_reports table."""

    id: str
    product_name: str
    product_desc: str | None = None
    risk_level: str | None = None
    similar_products: list[dict[str, Any]] | None = None
    recommendations: list[str] | None = None
    created_at: str

    @classmethod
    def from_orm_row(cls, row: Any) -> "SimilarityReportResponse":
        return cls(
            id=str(row.id),
            product_name=row.product_name,
            product_desc=row.product_desc,
            risk_level=row.risk_level,
            similar_products=row.similar_products,
            recommendations=row.recommendations,
            created_at=row.created_at.isoformat(),
        )


class PackagingReportResponse(BaseModel):
    """Serialised row from packaging_reports table."""

    id: str
    product1_name: str | None = None
    product2_name: str | None = None
    ocr_result: dict[str, Any] | None = None
    compliance_result: dict[str, Any] | None = None
    visual_similarity: dict[str, Any] | None = None
    risk_score: dict[str, Any] | None = None
    comparison: str | None = None
    risk_level: str | None = None
    created_at: str

    @classmethod
    def from_orm_row(cls, row: Any) -> "PackagingReportResponse":
        return cls(
            id=str(row.id),
            product1_name=row.product1_name,
            product2_name=row.product2_name,
            ocr_result=row.ocr_result,
            compliance_result=row.compliance_result,
            visual_similarity=row.visual_similarity,
            risk_score=row.risk_score,
            comparison=row.comparison,
            risk_level=row.risk_level,
            created_at=row.created_at.isoformat(),
        )


class ReportListResponse(BaseModel):
    """Paginated list wrapper for any report type."""

    items: list[Any]
    total: int
    limit: int
    offset: int
