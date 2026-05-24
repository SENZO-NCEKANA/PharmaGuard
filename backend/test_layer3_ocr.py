"""
Layer 3 — OCR pipeline test.

Checks (in order):
  1. ocr_service imports cleanly
  2. validate_image_upload() rejects empty bytes
  3. validate_image_upload() rejects wrong magic bytes
  4. validate_image_upload() accepts a valid PNG
  5. validate_image_upload() accepts a valid JPEG
  6. extract_packaging_text() returns correct keys (demo mode)
  7. extract_packaging_text() returns non-empty text (demo mode)
  8. run_ocr_agent() with no image returns no-image stub
  9. run_ocr_agent() with valid base64 PNG returns text + quality
 10. Quality scorer works correctly (_quality thresholds)
 11. OCR engine detection — report which engine is available (info only)

Run:
  cd backend
  ./venv/bin/python test_layer3_ocr.py
"""

import base64
import io
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
INFO = "\033[34mINFO\033[0m"
failures: list[tuple[str, str]] = []


def check(condition: bool, label: str, detail: str = "") -> None:
    if condition:
        print(f"  {PASS}  {label}")
    else:
        print(f"  {FAIL}  {label}  →  {detail}")
        failures.append((label, detail))


def info(label: str, detail: str = "") -> None:
    suffix = f"  →  {detail}" if detail else ""
    print(f"  {INFO}  {label}{suffix}")


# ---------------------------------------------------------------------------
# Minimal valid image builders (no PIL dependency required)
# ---------------------------------------------------------------------------

def _minimal_png() -> bytes:
    """Build a 1x1 white PNG from scratch — no external libs needed."""
    def _chunk(name: bytes, data: bytes) -> bytes:
        length = struct.pack(">I", len(data))
        crc = struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)
        return length + name + data + crc

    signature = b"\x89PNG\r\n\x1a\n"
    ihdr = _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    raw = b"\x00\xff\xff\xff"  # filter byte + RGB white pixel
    idat = _chunk(b"IDAT", zlib.compress(raw))
    iend = _chunk(b"IEND", b"")
    return signature + ihdr + idat + iend


def _minimal_jpeg() -> bytes:
    """Build a minimal but valid JPEG using PIL, or fall back to a raw 1x1 JFIF."""
    try:
        from PIL import Image
        img = Image.new("RGB", (4, 4), color=(255, 255, 255))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        return buf.getvalue()
    except ImportError:
        # Raw 1x1 white JFIF JPEG — valid enough for magic-byte check only
        return bytes([
            0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46,
            0x00, 0x01, 0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00,
            0xFF, 0xD9,
        ])


# ---------------------------------------------------------------------------
# Build a proper 50x20 PNG with PIL (for real OCR and base64 agent tests)
# ---------------------------------------------------------------------------

def _test_png_bytes() -> bytes:
    """Create a small white PNG — falls back to minimal PNG if PIL absent."""
    try:
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (200, 50), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((5, 10), "Paracetamol 500mg", fill=(0, 0, 0))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except ImportError:
        return _minimal_png()


print("\n══════════════════════════════════════")
print("  Layer 3 — OCR pipeline checks")
print("══════════════════════════════════════\n")

# ---------------------------------------------------------------------------
# 1. Import
# ---------------------------------------------------------------------------
print("[ 1 ] Imports")
try:
    from app.services.ocr_service import (
        extract_packaging_text,
        validate_image_upload,
        _is_valid_image_magic,
        _tesseract_available,
    )
    from app.agents.ocr_agent import run_ocr_agent, _quality
    print(f"  {PASS}  ocr_service imports cleanly")
    print(f"  {PASS}  ocr_agent imports cleanly")
    imports_ok = True
except Exception as exc:
    print(f"  {FAIL}  Import failed  →  {exc}")
    failures.append(("OCR imports", str(exc)))
    imports_ok = False

# ---------------------------------------------------------------------------
# 2-5. validate_image_upload
# ---------------------------------------------------------------------------
print("\n[ 2 ] Image validation — rejection cases")
if imports_ok:
    # Empty bytes
    try:
        validate_image_upload(b"")
        check(False, "Rejects empty bytes", "no exception raised")
    except ValueError:
        check(True, "Rejects empty bytes")
    except Exception as exc:
        check(False, "Rejects empty bytes", str(exc))

    # Wrong magic
    try:
        validate_image_upload(b"NOTANIMAGE" * 100)
        check(False, "Rejects invalid magic bytes", "no exception raised")
    except ValueError:
        check(True, "Rejects invalid magic bytes")
    except Exception as exc:
        check(False, "Rejects invalid magic bytes", str(exc))

    # Wrong content-type
    try:
        validate_image_upload(_minimal_png(), content_type="application/pdf")
        check(False, "Rejects unsupported content type", "no exception raised")
    except ValueError:
        check(True, "Rejects unsupported content type (application/pdf)")
    except Exception as exc:
        check(False, "Rejects unsupported content type", str(exc))

print("\n[ 3 ] Image validation — acceptance cases")
if imports_ok:
    # Valid PNG
    try:
        validate_image_upload(_minimal_png(), content_type="image/png")
        check(True, "Accepts valid PNG with correct content-type")
    except Exception as exc:
        check(False, "Accepts valid PNG", str(exc))

    # Valid JPEG
    try:
        validate_image_upload(_minimal_jpeg(), content_type="image/jpeg")
        check(True, "Accepts valid JPEG with correct content-type")
    except Exception as exc:
        check(False, "Accepts valid JPEG", str(exc))

    # Magic-byte check helper
    check(
        _is_valid_image_magic(_minimal_png()),
        "PNG magic bytes recognised",
        "returned False",
    )
    check(
        _is_valid_image_magic(_minimal_jpeg()),
        "JPEG magic bytes recognised",
        "returned False",
    )
    check(
        not _is_valid_image_magic(b"GARBAGE"),
        "Garbage bytes not recognised as valid",
        "returned True",
    )

# ---------------------------------------------------------------------------
# 4. extract_packaging_text — DEMO_MODE
# ---------------------------------------------------------------------------
print("\n[ 4 ] extract_packaging_text (demo mode)")
if imports_ok:
    try:
        # Force DEMO_MODE on temporarily
        from app.core.config import settings as _settings
        _original_demo = _settings.DEMO_MODE
        _settings.DEMO_MODE = True

        png = _test_png_bytes()
        result = extract_packaging_text(png, content_type="image/png")

        check("raw_text" in result, "Result has 'raw_text' key", str(result.keys()))
        check("lines" in result, "Result has 'lines' key", str(result.keys()))
        check(
            isinstance(result["raw_text"], str),
            "raw_text is a string",
            type(result["raw_text"]).__name__,
        )
        check(
            isinstance(result["lines"], list),
            "lines is a list",
            type(result["lines"]).__name__,
        )
        check(
            len(result["raw_text"]) > 0,
            "raw_text is non-empty",
            "got empty string",
        )
        check(
            len(result["lines"]) > 0,
            "lines list has at least one entry",
            "got empty list",
        )
        info("Sample text", result["raw_text"][:80].replace("\n", " | "))

        _settings.DEMO_MODE = _original_demo
    except Exception as exc:
        print(f"  {FAIL}  extract_packaging_text (demo)  →  {exc}")
        failures.append(("extract_packaging_text demo", str(exc)))

# ---------------------------------------------------------------------------
# 5. run_ocr_agent — edge cases
# ---------------------------------------------------------------------------
print("\n[ 5 ] run_ocr_agent — edge cases")
if imports_ok:
    # No image
    result_empty = run_ocr_agent("")
    check(
        result_empty.get("extracted_text") == "",
        "Empty input returns empty extracted_text",
        str(result_empty),
    )
    check(
        result_empty.get("quality") == "n/a",
        "Empty input quality == 'n/a'",
        str(result_empty.get("quality")),
    )
    check(
        "No image" in (result_empty.get("notes") or ""),
        "Empty input notes contain 'No image'",
        str(result_empty.get("notes")),
    )

    # Valid base64 PNG — DEMO_MODE
    print("\n[ 6 ] run_ocr_agent — valid image (demo mode)")
    try:
        from app.core.config import settings as _settings
        _settings.DEMO_MODE = True

        png_b64 = base64.b64encode(_test_png_bytes()).decode()
        result = run_ocr_agent(png_b64, content_type="image/png")

        check(
            isinstance(result.get("extracted_text"), str),
            "extracted_text is a string",
            type(result.get("extracted_text")).__name__,
        )
        check(
            result.get("quality") in ("high", "medium", "low"),
            "quality is high / medium / low",
            str(result.get("quality")),
        )
        check(
            isinstance(result.get("notes"), str),
            "notes is a string",
            type(result.get("notes")).__name__,
        )
        info("Quality", result.get("quality"))
        info("Text preview", (result.get("extracted_text") or "")[:80])

        _settings.DEMO_MODE = _original_demo
    except Exception as exc:
        print(f"  {FAIL}  run_ocr_agent (demo)  →  {exc}")
        failures.append(("run_ocr_agent demo", str(exc)))

# ---------------------------------------------------------------------------
# 6. Quality scorer
# ---------------------------------------------------------------------------
print("\n[ 7 ] Quality scorer")
if imports_ok:
    few_words = "one two three"
    medium_words = " ".join(["word"] * 15)
    many_words = " ".join(["word"] * 50)

    check(_quality(few_words) == "low", "3 words → quality 'low'", _quality(few_words))
    check(
        _quality(medium_words) == "medium",
        "15 words → quality 'medium'",
        _quality(medium_words),
    )
    check(_quality(many_words) == "high", "50 words → quality 'high'", _quality(many_words))
    check(_quality("") == "low", "Empty text → quality 'low'", _quality(""))

# ---------------------------------------------------------------------------
# 7. OCR engine detection (info only — not a failure if neither installed)
# ---------------------------------------------------------------------------
print("\n[ 8 ] OCR engine availability")
if imports_ok:
    # PaddleOCR
    try:
        from paddleocr import PaddleOCR  # noqa: F401
        info("PaddleOCR", "installed")
        paddle_ok = True
    except ImportError:
        info("PaddleOCR", "NOT installed (pip install paddleocr paddlepaddle)")
        paddle_ok = False

    # Tesseract
    tess_ok = _tesseract_available()
    if tess_ok:
        info("Tesseract", "binary found + pytesseract installed")
    else:
        info(
            "Tesseract",
            "NOT available (brew install tesseract && pip install pytesseract)",
        )

    if not paddle_ok and not tess_ok:
        info(
            "No real OCR engine installed",
            "DEMO_MODE will be used for packaging analysis",
        )
    else:
        engine = "PaddleOCR" if paddle_ok else "Tesseract"
        info("Active engine for real images", engine)

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 3 checks passed.\n")
    print("  ✓ OCR pipeline is operational. Ready for Layer 4 (Similarity engine).")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above before moving to Layer 4.")
    sys.exit(1)
