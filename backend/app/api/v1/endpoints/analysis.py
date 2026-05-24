"""
API endpoints for pharmaceutical text analysis.

All POST endpoints submit work asynchronously:
  - When Celery/Redis is available → task queued via .delay(), returns 202
  - When broker is unreachable   → task runs in local thread pool, same interface

Poll GET /analysis/tasks/{task_id} for status and result.
GET /reports*, /similarity-reports*, /packaging-reports* expose history.
"""
import base64
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.core.config import settings
from app.db.base import get_db
from app.schemas.analysis import (
    AnalysisReportResponse,
    EntityExtractionRequest,
    PackagingReportResponse,
    ProductClassificationRequest,
    ProductComparisonRequest,
    ReportListResponse,
    SimilarityDetectionRequest,
    SimilarityReportResponse,
    TextAnalysisRequest,
)
from app.schemas.tasks import TaskStatusResponse, TaskSubmittedResponse
from app.services.report_service import (
    count_analysis_reports,
    count_packaging_reports,
    count_similarity_reports,
    get_analysis_report,
    get_analysis_reports,
    get_packaging_report,
    get_packaging_reports,
    get_similarity_report,
    get_similarity_reports,
)
from app.tasks.analysis_tasks import (
    run_analyze_text,
    run_classify_product,
    run_compare_packaging,
    run_compare_products,
    run_detect_similarity,
    run_extract_entities,
)
from app.tasks.task_runner import (
    get_local_status,
    is_celery_available,
    submit_local,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _submit(celery_task: Any, *args: Any) -> str:
    """
    Submit a task via Celery when the broker is available, otherwise run
    it in the local thread pool.  Returns the task_id in both cases.
    """
    if is_celery_available():
        return celery_task.delay(*args).id
    return submit_local(celery_task.run, *args)


# ---------------------------------------------------------------------------
# POST endpoints — submit task, return 202 immediately
# ---------------------------------------------------------------------------

@router.post(
    "/analyze-text",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Analyze pharmaceutical text (async)",
)
def analyze_text(request: TextAnalysisRequest) -> TaskSubmittedResponse:
    task_id = _submit(
        run_analyze_text, request.text, request.analysis_type or "general"
    )
    return TaskSubmittedResponse(
        task_id=task_id, status="pending", message="Text analysis queued"
    )


@router.post(
    "/extract-entities",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Extract pharmaceutical entities (async)",
)
def extract_entities(
    request: EntityExtractionRequest,
) -> TaskSubmittedResponse:
    task_id = _submit(run_extract_entities, request.text)
    return TaskSubmittedResponse(
        task_id=task_id,
        status="pending",
        message="Entity extraction queued",
    )


@router.post(
    "/compare-products",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Compare pharmaceutical products (async)",
)
def compare_pharmaceutical_products(
    request: ProductComparisonRequest,
) -> TaskSubmittedResponse:
    task_id = _submit(
        run_compare_products,
        request.product1_name,
        request.product1_description,
        request.product2_name,
        request.product2_description,
    )
    return TaskSubmittedResponse(
        task_id=task_id,
        status="pending",
        message="Product comparison queued",
    )


@router.post(
    "/classify-product",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Classify pharmaceutical product (async)",
)
def classify_pharmaceutical_product(
    request: ProductClassificationRequest,
) -> TaskSubmittedResponse:
    task_id = _submit(
        run_classify_product,
        request.product_name,
        request.product_description,
    )
    return TaskSubmittedResponse(
        task_id=task_id,
        status="pending",
        message="Product classification queued",
    )


@router.post(
    "/detect-similarity",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Detect product similarity (async)",
)
def detect_product_similarity(
    request: SimilarityDetectionRequest,
) -> TaskSubmittedResponse:
    task_id = _submit(
        run_detect_similarity,
        request.product_name,
        request.product_description,
        request.existing_products,
    )
    return TaskSubmittedResponse(
        task_id=task_id,
        status="pending",
        message="Similarity detection queued",
    )


@router.post(
    "/compare-packaging",
    response_model=TaskSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Compare packaging images (async)",
)
async def compare_packaging_images(
    image1: UploadFile = File(..., description="Product A packaging image"),
    image2: UploadFile = File(..., description="Product B packaging image"),
    product1_name: Optional[str] = Form("Product A"),
    product2_name: Optional[str] = Form("Product B"),
    product1_description: Optional[str] = Form(None),
    product2_description: Optional[str] = Form(None),
) -> TaskSubmittedResponse:
    bytes1 = await image1.read()
    bytes2 = await image2.read()
    task_id = _submit(
        run_compare_packaging,
        base64.b64encode(bytes1).decode(),
        base64.b64encode(bytes2).decode(),
        image1.content_type,
        image2.content_type,
        (product1_name or "Product A").strip() or "Product A",
        (product2_name or "Product B").strip() or "Product B",
        product1_description,
        product2_description,
    )
    return TaskSubmittedResponse(
        task_id=task_id,
        status="pending",
        message="Packaging comparison queued",
    )


# ---------------------------------------------------------------------------
# Task status polling
# ---------------------------------------------------------------------------

@router.get(
    "/tasks/{task_id}",
    response_model=TaskStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Poll task status",
)
def get_task_status(task_id: str) -> TaskStatusResponse:
    from celery.result import AsyncResult

    result = AsyncResult(task_id, app=celery_app)

    # If Celery knows about this task (not PENDING), return Celery status
    if result.state != "PENDING":
        return TaskStatusResponse(
            task_id=task_id,
            status=result.state,
            result=result.result if result.successful() else None,
            error=str(result.result) if result.failed() else None,
        )

    # Fallback: check local in-process registry (broker may be unavailable)
    local = get_local_status(task_id)
    return TaskStatusResponse(**local)


# ---------------------------------------------------------------------------
# History / retrieval endpoints — read from PostgreSQL
# ---------------------------------------------------------------------------

@router.get(
    "/reports",
    status_code=status.HTTP_200_OK,
    summary="List analysis reports",
)
def list_analysis_reports(
    report_type: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> ReportListResponse:
    rows = get_analysis_reports(
        db, report_type=report_type, limit=limit, offset=offset
    )
    total = count_analysis_reports(db, report_type=report_type)
    return ReportListResponse(
        items=[AnalysisReportResponse.from_orm_row(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/reports/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Get a single analysis report",
)
def get_analysis_report_endpoint(
    report_id: UUID,
    db: Session = Depends(get_db),
) -> AnalysisReportResponse:
    row = get_analysis_report(db, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")
    return AnalysisReportResponse.from_orm_row(row)


@router.get(
    "/similarity-reports",
    status_code=status.HTTP_200_OK,
    summary="List similarity detection reports",
)
def list_similarity_reports(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> ReportListResponse:
    rows = get_similarity_reports(db, limit=limit, offset=offset)
    total = count_similarity_reports(db)
    return ReportListResponse(
        items=[SimilarityReportResponse.from_orm_row(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/similarity-reports/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Get a single similarity report",
)
def get_similarity_report_endpoint(
    report_id: UUID,
    db: Session = Depends(get_db),
) -> SimilarityReportResponse:
    row = get_similarity_report(db, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")
    return SimilarityReportResponse.from_orm_row(row)


@router.get(
    "/packaging-reports",
    status_code=status.HTTP_200_OK,
    summary="List packaging comparison reports",
)
def list_packaging_reports(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> ReportListResponse:
    rows = get_packaging_reports(db, limit=limit, offset=offset)
    total = count_packaging_reports(db)
    return ReportListResponse(
        items=[PackagingReportResponse.from_orm_row(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/packaging-reports/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Get a single packaging report",
)
def get_packaging_report_endpoint(
    report_id: UUID,
    db: Session = Depends(get_db),
) -> PackagingReportResponse:
    row = get_packaging_report(db, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")
    return PackagingReportResponse.from_orm_row(row)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Health check",
)
def health_check() -> Dict[str, Any]:
    return {
        "status": "healthy",
        "service": "pharmaceutical-analysis",
        "celery_available": is_celery_available(),
        "version": "1.0.0",
    }
