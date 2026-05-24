"""
LangChain tools wrapping existing PharmaGuard services.

Each tool is a thin adapter — all business logic lives in the service it delegates to.
Tools receive only string/JSON-serialisable arguments (LangChain constraint).
"""

import json
import logging

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def ocr_extract_text(image_base64: str, content_type: str = "image/jpeg") -> str:
    """Extract text from a base64-encoded pharmaceutical packaging image using OCR."""
    import base64

    try:
        from app.services.ocr_service import extract_packaging_text

        image_bytes = base64.b64decode(image_base64)
        result = extract_packaging_text(image_bytes, content_type)
        text = result.get("raw_text", "") or "\n".join(result.get("lines", []))
        return text.strip() or "No text could be extracted from the image."
    except Exception as exc:
        logger.warning("ocr_extract_text failed: %s", exc)
        return f"OCR extraction failed: {exc}"


@tool
def retrieve_regulations(query: str) -> str:
    """Retrieve relevant pharmaceutical regulations and guidelines for a given query or product."""
    try:
        from app.rag.retriever import get_rag_context

        context = get_rag_context(query)
        return (
            context.strip() if context else "No relevant regulations found in the knowledge base."
        )
    except Exception as exc:
        logger.warning("retrieve_regulations failed: %s", exc)
        return f"Regulation retrieval failed: {exc}"


@tool
def check_label_compliance(text: str) -> str:
    """
    Check pharmaceutical label text for regulatory compliance.
    Verifies warnings, dosage instructions, storage conditions, batch number, expiry date,
    active ingredients, and manufacturer information.
    """
    try:
        from app.services.label_compliance import check_label_compliance as _check

        result = _check(text)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as exc:
        logger.warning("check_label_compliance failed: %s", exc)
        return f"Label compliance check failed: {exc}"


@tool
def search_similar_products(query: str) -> str:
    """
    Search registered medicines for Look-Alike Sound-Alike (LASA) confusion risks.
    Returns the top 5 most similar products with similarity scores.
    """
    try:
        from app.vector.product_index import get_product_index

        index = get_product_index()
        if not index or not index.is_loaded:
            return "Product similarity index not yet built — no LASA comparison available."
        results = index.search(query, top_k=5)
        if not results:
            return "No similar products found in the registered product database."
        return json.dumps(results, ensure_ascii=False, indent=2)
    except Exception as exc:
        logger.warning("search_similar_products failed: %s", exc)
        return f"Product similarity search failed: {exc}"


@tool
def analyze_product_text(text: str) -> str:
    """
    AI-powered analysis of pharmaceutical product text.
    Extracts entities (active ingredients, dosage, warnings), identifies risks,
    and provides regulatory recommendations.
    """
    try:
        from app.services.gemini_service import analyze_product_text as _analyze

        result = _analyze(text)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as exc:
        logger.warning("analyze_product_text failed: %s", exc)
        return f"Product text analysis failed: {exc}"


ALL_TOOLS = [
    ocr_extract_text,
    retrieve_regulations,
    check_label_compliance,
    search_similar_products,
    analyze_product_text,
]
