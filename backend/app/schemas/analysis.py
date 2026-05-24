"""
Schemas for pharmaceutical text analysis using OpenAI.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    """Request schema for pharmaceutical text analysis."""
    text: str = Field(..., description="Pharmaceutical text to analyze")
    analysis_type: Optional[str] = Field(
        "general",
        description="Type of analysis: general, safety, efficacy, or regulatory"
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
    existing_products: List[Dict[str, str]] = Field(
        ...,
        description="List of existing products with 'name' and 'description' keys"
    )


class AnalysisResponse(BaseModel):
    """Response schema for text analysis."""
    success: bool = Field(..., description="Whether the analysis was successful")
    analysis: Optional[str] = Field(None, description="Analysis result")
    key_findings: Optional[List[str]] = Field(None, description="Key findings from analysis")
    recommendations: Optional[List[str]] = Field(None, description="Recommendations")
    error: Optional[str] = Field(None, description="Error message if analysis failed")


class EntityExtractionResponse(BaseModel):
    """Response schema for entity extraction."""
    success: bool = Field(..., description="Whether extraction was successful")
    entities: Optional[Dict[str, List[str]]] = Field(
        None,
        description="Extracted entities by category"
    )
    error: Optional[str] = Field(None, description="Error message if extraction failed")


class ComparisonResponse(BaseModel):
    """Response schema for product comparison."""
    success: bool = Field(..., description="Whether comparison was successful")
    comparison: Optional[str] = Field(None, description="Detailed comparison")
    similarities: Optional[List[str]] = Field(None, description="Key similarities")
    differences: Optional[List[str]] = Field(None, description="Key differences")
    risk_assessment: Optional[str] = Field(None, description="Risk assessment")
    error: Optional[str] = Field(None, description="Error message if comparison failed")


class ClassificationResponse(BaseModel):
    """Response schema for product classification."""
    success: bool = Field(..., description="Whether classification was successful")
    category: Optional[str] = Field(None, description="Product category")
    subcategory: Optional[str] = Field(None, description="Product subcategory")
    therapeutic_area: Optional[str] = Field(None, description="Therapeutic area")
    regulatory_class: Optional[str] = Field(None, description="Regulatory classification")
    confidence: Optional[float] = Field(None, description="Classification confidence score")
    error: Optional[str] = Field(None, description="Error message if classification failed")


class SimilarityDetectionResponse(BaseModel):
    """Response schema for similarity detection."""
    success: bool = Field(..., description="Whether detection was successful")
    similar_products: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="List of similar products with similarity scores"
    )
    risk_level: Optional[str] = Field(None, description="Overall risk level")
    recommendations: Optional[List[str]] = Field(None, description="Recommendations")
    error: Optional[str] = Field(None, description="Error message if detection failed")


# ---------------------------------------------------------------------------
# Report persistence schemas
# ---------------------------------------------------------------------------

class AnalysisReportResponse(BaseModel):
    """Serialised row from analysis_reports table."""
    id: str
    report_type: str
    input_text: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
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
    product_desc: Optional[str] = None
    risk_level: Optional[str] = None
    similar_products: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[str]] = None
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
    product1_name: Optional[str] = None
    product2_name: Optional[str] = None
    ocr_result: Optional[Dict[str, Any]] = None
    compliance_result: Optional[Dict[str, Any]] = None
    visual_similarity: Optional[Dict[str, Any]] = None
    risk_score: Optional[Dict[str, Any]] = None
    comparison: Optional[str] = None
    risk_level: Optional[str] = None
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
    items: List[Any]
    total: int
    limit: int
    offset: int
