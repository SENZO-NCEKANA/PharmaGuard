"""
Schemas for packaging image OCR and comparison.
"""

from typing import Literal

from pydantic import BaseModel, Field


class PackagingOcrResult(BaseModel):
    """OCR output for a single packaging image."""

    raw_text: str = Field(..., description="Full extracted text")
    lines: list[str] = Field(default_factory=list, description="Line-by-line OCR text")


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

    required_labeling: list[ComplianceItem] = Field(
        default_factory=list, description="Required labeling elements"
    )
    safety_warnings: list[ComplianceItem] | None = Field(
        None, description="Paracetamol safety warnings when applicable"
    )
    summary: ComplianceSummary = Field(..., description="Aggregate found/missing counts")


class ComparePackagingResponse(BaseModel):
    """Response for compare-packaging multipart endpoint."""

    success: bool = Field(..., description="Whether the operation succeeded")
    product1_ocr: PackagingOcrResult | None = Field(None, description="OCR for product A image")
    product2_ocr: PackagingOcrResult | None = Field(None, description="OCR for product B image")
    product1_compliance: LabelComplianceResult | None = Field(
        None, description="Label compliance for product A"
    )
    product2_compliance: LabelComplianceResult | None = Field(
        None, description="Label compliance for product B"
    )
    visual_similarity: dict | None = Field(
        None, description="Image similarity score and method (CLIP / ResNet50 / histogram+SSIM)"
    )
    risk_score: dict | None = Field(
        None, description="Multi-signal risk score breakdown from the risk scorer"
    )
    comparison: str | None = Field(None, description="Detailed comparison narrative")
    similarities: list[str] | None = Field(None, description="Key similarities")
    differences: list[str] | None = Field(None, description="Key differences")
    risk_assessment: str | None = Field(None, description="Risk assessment summary")
    error: str | None = Field(None, description="Error message if failed")
