"""
OCR service for pharmaceutical packaging images.

Fallback chain (each tried in order, skipped on ImportError):
  1. PaddleOCR  — best accuracy, requires paddleocr + paddlepaddle (~2 GB)
  2. Tesseract  — good accuracy, requires tesseract binary + pytesseract
  3. ValueError  — raises with a clear install instruction so the caller
                   can surface a useful error to the user
"""
import io
import logging
import shutil
from typing import Any, Dict, List, Optional, Set

from app.core.config import settings
from app.services.mock_ocr_service import extract_packaging_text_mock

logger = logging.getLogger(__name__)

ALLOWED_CONTENT_TYPES: Set[str] = {
    "image/jpeg",
    "image/jpg",
    "image/png",
}

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_JPEG_MAGIC = b"\xff\xd8\xff"

# Lazy globals
_paddle_ocr = None


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _is_valid_image_magic(image_bytes: bytes) -> bool:
    return (
        image_bytes.startswith(_PNG_MAGIC)
        or image_bytes.startswith(_JPEG_MAGIC)
    )


def validate_image_upload(
    image_bytes: bytes, content_type: Optional[str] = None
) -> None:
    """Raise ValueError for oversized, empty, or invalid image files."""
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(image_bytes) > max_bytes:
        raise ValueError(
            f"Image exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB} MB"
        )
    if len(image_bytes) == 0:
        raise ValueError("Image file is empty")
    if content_type and content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise ValueError(
            f"Unsupported image type: {content_type}. Use JPEG or PNG."
        )
    if not _is_valid_image_magic(image_bytes):
        raise ValueError("Invalid image file: not a valid JPEG or PNG")
    try:
        from PIL import Image
        Image.open(io.BytesIO(image_bytes)).verify()
    except ImportError:
        pass
    except Exception as exc:
        raise ValueError(f"Invalid image file: {exc}") from exc


# ---------------------------------------------------------------------------
# Backend 1: PaddleOCR
# ---------------------------------------------------------------------------

def _get_paddle_ocr():
    global _paddle_ocr
    if _paddle_ocr is None:
        from paddleocr import PaddleOCR
        parts = settings.OCR_LANGUAGES.split(",")
        langs = [p.strip() for p in parts if p.strip()]
        lang = langs[0] if langs else "en"
        _paddle_ocr = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)
    return _paddle_ocr


def _extract_with_paddle(image_bytes: bytes) -> Dict[str, Any]:
    import numpy as np
    from PIL import Image

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    ocr = _get_paddle_ocr()
    result = ocr.ocr(np.array(img), cls=True)

    lines: List[str] = []
    if result and result[0]:
        for line in result[0]:
            if line and len(line) >= 2:
                text = str(line[1][0]).strip()
                if text:
                    lines.append(text)

    return {"raw_text": "\n".join(lines), "lines": lines}


# ---------------------------------------------------------------------------
# Backend 2: Tesseract
# ---------------------------------------------------------------------------

def _tesseract_available() -> bool:
    """True if both the binary and the Python wrapper are present."""
    if shutil.which("tesseract") is None:
        return False
    try:
        import pytesseract  # noqa: F401
        return True
    except ImportError:
        return False


def _preprocess_for_ocr(image_bytes: bytes):
    """
    Return a grayscale, contrast-enhanced PIL image ready for Tesseract.

    Steps:
      1. Upscale to at least 1 500 px wide — Tesseract accuracy drops sharply
         below ~150 DPI and most phone photos are fine but some crops are small.
      2. Convert to greyscale.
      3. Boost contrast so text stands out from coloured backgrounds.
      4. Sharpen slightly to help with soft edges.
    """
    from PIL import Image, ImageEnhance, ImageFilter

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # 1. Upscale if narrow
    w, h = img.size
    if w < 1500:
        scale = 1500 / w
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    # 2. Greyscale
    img = img.convert("L")

    # 3. Contrast
    img = ImageEnhance.Contrast(img).enhance(2.0)

    # 4. Sharpen
    img = img.filter(ImageFilter.SHARPEN)

    return img


def _extract_with_tesseract(image_bytes: bytes) -> Dict[str, Any]:
    """
    Run Tesseract with several PSM modes and return the result with
    the most lines (heuristic for best extraction on packaging images).
    """
    import pytesseract

    processed = _preprocess_for_ocr(image_bytes)

    # PSM 11 = sparse text (best for labels with scattered text blocks)
    # PSM 6  = single uniform block (good for dense text regions)
    # PSM 3  = fully automatic (general fallback)
    best_lines: List[str] = []
    best_raw = ""

    for psm in (11, 6, 3):
        try:
            config = f"--oem 1 --psm {psm}"
            raw: str = pytesseract.image_to_string(
                processed, lang="eng", config=config
            ).strip()
            lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
            if len(lines) > len(best_lines):
                best_lines = lines
                best_raw = raw
        except Exception as exc:
            logger.debug("Tesseract PSM %d failed: %s", psm, exc)

    logger.info(
        "Tesseract best result: PSM scan produced %d lines", len(best_lines)
    )
    return {"raw_text": best_raw, "lines": best_lines}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_packaging_text(
    image_bytes: bytes,
    content_type: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Extract text from a packaging image.

    Returns dict with keys:
      raw_text (str)   — full extracted text
      lines    (list)  — line-by-line text
    """
    validate_image_upload(image_bytes, content_type)

    if settings.DEMO_MODE:
        return extract_packaging_text_mock(image_bytes)

    # --- Try PaddleOCR ---
    try:
        result = _extract_with_paddle(image_bytes)
        logger.info("OCR via PaddleOCR (%d lines)", len(result["lines"]))
        return result
    except ImportError:
        logger.info("PaddleOCR not installed — trying Tesseract")
    except Exception as exc:
        logger.warning("PaddleOCR failed (%s) — trying Tesseract", exc)

    # --- Try Tesseract ---
    if _tesseract_available():
        try:
            result = _extract_with_tesseract(image_bytes)
            logger.info("OCR via Tesseract (%d lines)", len(result["lines"]))
            return result
        except Exception as exc:
            logger.warning("Tesseract failed: %s", exc)
            raise ValueError(f"Tesseract OCR failed: {exc}") from exc

    raise ValueError(
        "No OCR engine available. "
        "Install either PaddleOCR (pip install paddleocr paddlepaddle) "
        "or Tesseract (brew install tesseract && pip install pytesseract)."
    )
