"""
Schemas for packaging image OCR and comparison.
"""
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class PackagingOcrResult(BaseModel):
    """OCR output for a single packaging image."""
    raw_text: str = Field(..., description="Full extracted text")
    lines: List[str] = Field(default_factory=list, description="Line-by-line OCR text")


class ComplianceItem(BaseModel):
    """Single compliance checklist item."""
    id: str = Field(..., description="Rule identifier")
    label: str = Field(..., description="Human-readable requirement")
    status: Literal["found", "missing"] = Field(..., description="Whether text matched")


class ComplianceSummary(BaseModel):
    """Aggregate counts for compliance checklist."""
    found: int = Field(..., description="Number of items found")
    missing: int = Field(..., description="Number of items missing")
    total: int = Field(..., description="Total items evaluated")


class LabelComplianceResult(BaseModel):
    """Label compliance check for one product."""
    required_labeling: List[ComplianceItem] = Field(
        default_factory=list, description="Required labeling elements"
    )
    safety_warnings: Optional[List[ComplianceItem]] = Field(
        None, description="Paracetamol safety warnings when applicable"
    )
    summary: ComplianceSummary = Field(..., description="Aggregate found/missing counts")


class ComparePackagingResponse(BaseModel):
    """Response for compare-packaging multipart endpoint."""
    success: bool = Field(..., description="Whether the operation succeeded")
    product1_ocr: Optional[PackagingOcrResult] = Field(None, description="OCR for product A image")
    product2_ocr: Optional[PackagingOcrResult] = Field(None, description="OCR for product B image")
    product1_compliance: Optional[LabelComplianceResult] = Field(
        None, description="Label compliance for product A"
    )
    product2_compliance: Optional[LabelComplianceResult] = Field(
        None, description="Label compliance for product B"
    )
    visual_similarity: Optional[dict] = Field(
        None, description="Image similarity score and method (CLIP / ResNet50 / histogram+SSIM)"
    )
    risk_score: Optional[dict] = Field(
        None, description="Multi-signal risk score breakdown from the risk scorer"
    )
    comparison: Optional[str] = Field(None, description="Detailed comparison narrative")
    similarities: Optional[List[str]] = Field(None, description="Key similarities")
    differences: Optional[List[str]] = Field(None, description="Key differences")
    risk_assessment: Optional[str] = Field(None, description="Risk assessment summary")
    error: Optional[str] = Field(None, description="Error message if failed")
