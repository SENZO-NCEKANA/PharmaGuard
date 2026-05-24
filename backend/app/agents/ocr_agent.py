"""
OCR Agent — extracts text from pharmaceutical packaging images.

Calls ocr_service directly (no LLM needed — OCR is deterministic).
Output: {"extracted_text": str, "quality": str, "notes": str}
"""
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)

_NO_IMAGE: Dict[str, Any] = {
    "extracted_text": "",
    "quality": "n/a",
    "notes": "No image provided.",
}


def _quality(text: str) -> str:
    words = len(text.split())
    if words >= 40:
        return "high"
    if words >= 10:
        return "medium"
    return "low"


def run_ocr_agent(
    image_base64: str,
    content_type: str = "image/jpeg",
) -> Dict[str, Any]:
    """
    Extract text from a base64-encoded packaging image.
    Returns structured result with quality assessment.
    """
    if not image_base64 or not image_base64.strip():
        return dict(_NO_IMAGE)

    try:
        import base64
        from app.services.ocr_service import extract_packaging_text

        image_bytes = base64.b64decode(image_base64)
        result = extract_packaging_text(image_bytes, content_type)
        text = (
            result.get("raw_text", "")
            or "\n".join(result.get("lines", []))
        ).strip()

        return {
            "extracted_text": text,
            "quality": _quality(text) if text else "low",
            "notes": (
                "Text extracted successfully."
                if text else "No text detected in image."
            ),
            "_steps": [{
                "tool": "ocr_extract_text",
                "input": {"content_type": content_type},
                "output": text[:200],
            }],
        }
    except Exception as exc:
        logger.exception("OCR Agent failed")
        return {
            "extracted_text": "",
            "quality": "error",
            "notes": f"OCR failed: {exc}",
            "_steps": [],
        }
