"""
Gemini-backed pharmaceutical text analysis helpers.
"""
import logging
from typing import Any, Dict, List

from app.core.config import settings
from app.services.gemini_utils import (
    DEFAULT_GEMINI_MODEL,
    generate_with_fallback,
    parse_json_block,
    safe_float,
    safe_int,
)

logger = logging.getLogger(__name__)


def _generate(prompt: str) -> str:
    api_key = (settings.GEMINI_API_KEY or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set")

    preferred = (settings.GEMINI_MODEL or DEFAULT_GEMINI_MODEL).strip()
    return generate_with_fallback(
        prompt,
        api_key=api_key,
        preferred_model=preferred,
    )


def analyze_product_text(text: str) -> Dict[str, Any]:
    prompt = (
        "Analyze this pharmaceutical product text. Return JSON with keys: "
        "entities (object), keywords (array of strings), summary (string), "
        "raw_analysis (string).\n\n"
        f"Text:\n{text}"
    )
    raw = _generate(prompt)
    parsed = parse_json_block(raw)
    if parsed:
        return {
            "entities": parsed.get("entities", {}),
            "keywords": parsed.get("keywords", []),
            "summary": parsed.get("summary", ""),
            "raw_analysis": parsed.get("raw_analysis", raw),
        }
    return {
        "entities": {},
        "keywords": [],
        "summary": raw[:200],
        "raw_analysis": raw,
    }


def extract_product_entities(text: str) -> List[Dict[str, Any]]:
    prompt = (
        "Extract pharmaceutical entities from the text. Return JSON: "
        '{"entities": [{"type": str, "text": str, "confidence": float}]}\n\n'
        f"Text:\n{text}"
    )
    raw = _generate(prompt)
    parsed = parse_json_block(raw)
    if parsed and isinstance(parsed.get("entities"), list):
        return parsed["entities"]
    return [{"type": "analysis", "text": raw, "confidence": 0.7}]


def _to_str(value: Any, fallback: str = "") -> str:
    """Coerce any Gemini JSON value to a plain string."""
    if value is None:
        return fallback
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        import json
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def compare_products(text1: str, text2: str) -> Dict[str, Any]:
    prompt = (
        "Compare these pharmaceutical products. Return JSON with these keys:\n"
        "  similarity_score (integer 0-100),\n"
        "  same_ingredient (boolean),\n"
        "  same_dosage (boolean),\n"
        "  same_manufacturer (boolean),\n"
        "  same_indication (boolean),\n"
        "  confusion_risk (string: low | medium | high),\n"
        "  differences (array of strings),\n"
        "  raw_comparison (string — plain text summary of the comparison),\n"
        "  analysis (string — detailed narrative analysis).\n\n"
        f"PRODUCT 1:\n{text1}\n\nPRODUCT 2:\n{text2}"
    )
    raw = _generate(prompt)
    parsed = parse_json_block(raw)
    if parsed:
        return {
            "similarity_score": safe_int(parsed.get("similarity_score"), 50),
            "same_ingredient": bool(parsed.get("same_ingredient", False)),
            "same_dosage": bool(parsed.get("same_dosage", False)),
            "same_manufacturer": bool(parsed.get("same_manufacturer", False)),
            "same_indication": bool(parsed.get("same_indication", False)),
            "confusion_risk": _to_str(parsed.get("confusion_risk"), "medium"),
            "differences": parsed.get("differences", []),
            "raw_comparison": _to_str(parsed.get("raw_comparison"), raw),
            "analysis": _to_str(parsed.get("analysis"), raw),
        }
    return {
        "similarity_score": 50,
        "same_ingredient": False,
        "same_dosage": False,
        "same_manufacturer": False,
        "same_indication": False,
        "confusion_risk": "medium",
        "differences": [],
        "raw_comparison": raw,
        "analysis": raw,
    }


def classify_product(text: str) -> Dict[str, Any]:
    prompt = (
        "Classify this pharmaceutical product. Return JSON: "
        "category (string), confidence (0-1 float), reasoning (string).\n\n"
        f"Text:\n{text}"
    )
    raw = _generate(prompt)
    parsed = parse_json_block(raw)
    if parsed:
        return {
            "category": parsed.get("category", "Pharmaceutical product"),
            "confidence": safe_float(parsed.get("confidence"), 0.8),
            "reasoning": parsed.get("reasoning", raw),
        }
    return {
        "category": "Pharmaceutical product",
        "confidence": 0.8,
        "reasoning": raw,
    }


def detect_similarity_risk(text1: str, text2: str) -> Dict[str, Any]:
    prompt = (
        "Assess look-alike / sound-alike risk between these products. Return JSON: "
        "risk_level (low|medium|high), risk_score (0-100), name_risk, packaging_risk, "
        "dosage_risk (ints), concerns (array), recommendations (array), analysis (string).\n\n"
        f"PRODUCT 1:\n{text1}\n\nPRODUCT 2:\n{text2}"
    )
    raw = _generate(prompt)
    parsed = parse_json_block(raw)
    if parsed:
        return {
            "risk_level": parsed.get("risk_level", "medium"),
            "risk_score": safe_int(parsed.get("risk_score"), 50),
            "name_risk": safe_int(parsed.get("name_risk"), 50),
            "packaging_risk": safe_int(parsed.get("packaging_risk"), 40),
            "dosage_risk": safe_int(parsed.get("dosage_risk"), 30),
            "concerns": parsed.get("concerns", []),
            "recommendations": parsed.get("recommendations", []),
            "analysis": parsed.get("analysis", raw),
        }
    return {
        "risk_level": "medium",
        "risk_score": 50,
        "name_risk": 50,
        "packaging_risk": 40,
        "dosage_risk": 30,
        "concerns": [raw[:500]],
        "recommendations": ["Review with a qualified professional"],
        "analysis": raw,
    }
