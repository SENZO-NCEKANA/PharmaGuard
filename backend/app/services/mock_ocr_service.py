"""
Mock OCR service for DEMO_MODE — returns realistic pharmaceutical label text.
"""
import hashlib
import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

# Product A: mostly complete label (for demo compliance checklist)
_SAMPLE_A: Dict[str, Any] = {
    "lines": [
        "PainBloc",
        "Paracetamol 500mg",
        "Active ingredient: Paracetamol 500mg per tablet",
        "Dosage: Take 1-2 tablets every 4-6 hours. Do not exceed 8 tablets in 24 hours.",
        "Warning: Do not use with other paracetamol products.",
        "Caution: Overdose may cause serious liver damage.",
        "Allergic reactions may occur. Ask about medication interactions.",
        "Storage: Store in a cool, dry place below 25°C.",
        "Manufactured by PharmaGuard Labs",
        "LOT12345",
        "Exp: 12/2026",
        "Reg. No. A12/3.4/5678",
    ],
}

# Product B: partial label — missing several warnings and storage
_SAMPLE_B: Dict[str, Any] = {
    "lines": [
        "PainBlock Extra",
        "Paracetamol 500mg",
        "Coated tablets",
        "Take as directed",
        "Batch LOT98765",
        "Expiry: 06/2027",
        "Manufactured by PharmaCorp",
        "Similar blue label layout",
    ],
}

_SAMPLE_LABELS: List[Dict[str, Any]] = [_SAMPLE_A, _SAMPLE_B]


def extract_packaging_text_mock(image_bytes: bytes) -> Dict[str, Any]:
    """Return deterministic mock OCR based on image content hash."""
    logger.info("[DEMO MODE] Mock OCR on %d bytes", len(image_bytes))
    idx = int(hashlib.md5(image_bytes).hexdigest(), 16) % len(_SAMPLE_LABELS)
    lines = list(_SAMPLE_LABELS[idx]["lines"])
    raw_text = "\n".join(lines)
    return {"raw_text": raw_text, "lines": lines}
