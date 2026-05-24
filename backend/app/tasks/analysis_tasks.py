"""
Celery tasks for all heavy pharmaceutical analysis operations.

Each task:
  - Creates its own DB session (never receives one from the caller)
  - Runs the same logic previously in the synchronous endpoint
  - Saves results to PostgreSQL via report_service
  - Returns the serialised result dict (stored in Redis by Celery)
"""

import base64
import logging
from typing import Any

from app.celery_app import celery_app
from app.core.config import settings

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Provider selection (mirrors analysis.py — resolved once at import time)
# ---------------------------------------------------------------------------


def _use_gemini() -> bool:
    if settings.DEMO_MODE:
        return False
    provider = (settings.ANALYSIS_PROVIDER or "gemini").strip().lower()
    return provider == "gemini" and bool(settings.GEMINI_API_KEY)


if settings.DEMO_MODE:
    from app.services.mock_analysis_service import (
        analyze_product_text_mock as _analyze_text_fn,
    )
    from app.services.mock_analysis_service import (
        classify_product_mock as _classify_product_fn,
    )
    from app.services.mock_analysis_service import (
        compare_products_mock as _compare_products_fn,
    )
    from app.services.mock_analysis_service import (
        detect_similarity_risk_mock as _detect_risk_fn,
    )
    from app.services.mock_analysis_service import (
        extract_product_entities_mock as _extract_entities_fn,
    )
elif _use_gemini():
    from app.services.gemini_service import (
        analyze_product_text as _analyze_text_fn,
    )
    from app.services.gemini_service import (
        classify_product as _classify_product_fn,
    )
    from app.services.gemini_service import (
        compare_products as _compare_products_fn,
    )
    from app.services.gemini_service import (
        detect_similarity_risk as _detect_risk_fn,
    )
    from app.services.gemini_service import (
        extract_product_entities as _extract_entities_fn,
    )
else:
    from app.services.mock_analysis_service import (
        analyze_product_text_mock as _analyze_text_fn,
    )
    from app.services.mock_analysis_service import (
        classify_product_mock as _classify_product_fn,
    )
    from app.services.mock_analysis_service import (
        compare_products_mock as _compare_products_fn,
    )
    from app.services.mock_analysis_service import (
        detect_similarity_risk_mock as _detect_risk_fn,
    )
    from app.services.mock_analysis_service import (
        extract_product_entities_mock as _extract_entities_fn,
    )


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _get_db():
    from app.db.base import SessionLocal

    return SessionLocal()


def _regulatory_flags(result: dict[str, Any]) -> list[str]:
    flags: list[str] = []
    if result.get("same_ingredient"):
        flags.append("same active ingredient")
    if result.get("same_dosage"):
        flags.append("same dosage / strength")
    if result.get("same_manufacturer"):
        flags.append("same manufacturer")
    if result.get("same_indication"):
        flags.append("same indication")
    return flags


def _force_str(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    import json

    try:
        return json.dumps(value, ensure_ascii=False)
    except Exception:
        return str(value)


def _comparison_from_result(result: dict[str, Any]) -> dict[str, Any]:
    raw = result.get("raw_comparison") or result.get("analysis") or ""
    comparison = _force_str(raw)
    similarity_score = result.get("similarity_score", 0)
    similarities: list[str] = []
    if result.get("same_ingredient"):
        similarities.append("Same active ingredient")
    if result.get("same_dosage"):
        similarities.append("Same dosage/strength")
    if result.get("same_manufacturer"):
        similarities.append("Same manufacturer")
    if result.get("same_indication"):
        similarities.append("Same indication")
    differences = result.get("differences", [])
    if isinstance(differences, str):
        differences = [differences]
    elif isinstance(differences, dict):
        differences = [_force_str(differences)]
    confusion_risk = _force_str(result.get("confusion_risk")) or "unknown"
    return {
        "comparison": comparison or None,
        "similarities": similarities or None,
        "differences": differences or None,
        "risk_assessment": (f"Similarity: {similarity_score}%, Confusion risk: {confusion_risk}"),
    }


# ---------------------------------------------------------------------------
# Task 1: Text analysis
# ---------------------------------------------------------------------------


@celery_app.task(name="run_analyze_text", bind=True)
def run_analyze_text(self, text: str, analysis_type: str = "general") -> dict[str, Any]:
    from app.services.report_service import save_analysis_report

    db = _get_db()
    try:
        raw = _analyze_text_fn(text=text)
        analysis = raw.get("raw_analysis") or raw.get("summary", "")
        entities = raw.get("entities", [])
        keywords = raw.get("keywords", [])

        key_findings: list[str] = []
        if isinstance(entities, list):
            key_findings = [f"{e.get('type', 'Entity')}: {e.get('text', '')}" for e in entities[:5]]
        elif isinstance(entities, dict):
            for etype, elist in entities.items():
                if isinstance(elist, list) and elist:
                    key_findings.append(f"{etype}: {', '.join(elist[:3])}")

        recommendations = [f"Review: {kw}" for kw in keywords[:3]] if keywords else []
        result = {
            "success": True,
            "analysis": analysis,
            "key_findings": key_findings or None,
            "recommendations": recommendations or None,
            "error": None,
        }
        save_analysis_report(
            db,
            report_type="text_analysis",
            input_text=text,
            result=result,
            success=True,
        )
        return result
    except Exception as exc:
        logger.exception("run_analyze_text failed")
        result = {"success": False, "error": str(exc)}
        save_analysis_report(
            db,
            report_type="text_analysis",
            input_text=text,
            result=result,
            success=False,
        )
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 2: Entity extraction
# ---------------------------------------------------------------------------


@celery_app.task(name="run_extract_entities", bind=True)
def run_extract_entities(self, text: str) -> dict[str, Any]:
    from app.services.report_service import save_analysis_report

    db = _get_db()
    try:
        entities_list = _extract_entities_fn(text=text)
        entities_dict: dict[str, list] = {}
        if isinstance(entities_list, list):
            for entity in entities_list:
                if isinstance(entity, dict):
                    etype = entity.get("type", "unknown")
                    etext = entity.get("text", "")
                    entities_dict.setdefault(etype, []).append(etext)
        result = {"success": True, "entities": entities_dict or None, "error": None}
        save_analysis_report(
            db,
            report_type="entity_extraction",
            input_text=text,
            result=result,
            success=True,
        )
        return result
    except Exception as exc:
        logger.exception("run_extract_entities failed")
        result = {"success": False, "entities": None, "error": str(exc)}
        save_analysis_report(
            db,
            report_type="entity_extraction",
            input_text=text,
            result=result,
            success=False,
        )
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 3: Product comparison
# ---------------------------------------------------------------------------


@celery_app.task(name="run_compare_products", bind=True)
def run_compare_products(
    self,
    product1_name: str,
    product1_desc: str,
    product2_name: str,
    product2_desc: str,
) -> dict[str, Any]:
    from app.services.report_service import save_analysis_report

    input_text = f"{product1_name} vs {product2_name}"
    db = _get_db()
    try:
        raw = _compare_products_fn(
            text1=f"{product1_name}: {product1_desc}",
            text2=f"{product2_name}: {product2_desc}",
        )
        fields = _comparison_from_result(raw)
        result = {"success": True, "error": None, **fields}
        save_analysis_report(
            db,
            report_type="comparison",
            input_text=input_text,
            result=result,
            success=True,
        )
        return result
    except Exception as exc:
        logger.exception("run_compare_products failed")
        result = {"success": False, "error": str(exc)}
        save_analysis_report(
            db,
            report_type="comparison",
            input_text=input_text,
            result=result,
            success=False,
        )
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 4: Product classification
# ---------------------------------------------------------------------------


@celery_app.task(name="run_classify_product", bind=True)
def run_classify_product(self, product_name: str, product_desc: str) -> dict[str, Any]:
    from app.services.report_service import save_analysis_report

    input_text = f"{product_name}: {product_desc}"
    db = _get_db()
    try:
        raw = _classify_product_fn(text=input_text)
        result = {
            "success": True,
            "category": raw.get("category", "Pharmaceutical product"),
            "regulatory_class": raw.get("category"),
            "confidence": raw.get("confidence"),
            "error": None,
        }
        save_analysis_report(
            db,
            report_type="classification",
            input_text=input_text,
            result=result,
            success=True,
        )
        return result
    except Exception as exc:
        logger.exception("run_classify_product failed")
        result = {"success": False, "error": str(exc)}
        save_analysis_report(
            db,
            report_type="classification",
            input_text=input_text,
            result=result,
            success=False,
        )
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 5: Similarity detection
# ---------------------------------------------------------------------------


@celery_app.task(name="run_detect_similarity", bind=True)
def run_detect_similarity(
    self,
    product_name: str,
    product_desc: str,
    existing_products: list[dict[str, str]],
) -> dict[str, Any]:
    from app.nlp.similarity import compute_name_similarity
    from app.risk.scorer import compute_risk_score
    from app.services.report_service import save_similarity_report

    new_text = f"{product_name}: {product_desc}"
    db = _get_db()
    try:
        similar_products: list[dict[str, Any]] = []
        max_risk_score: float = 0.0

        for existing in existing_products:
            ex_name = existing.get("name", "")
            ex_desc = existing.get("description", "")
            ex_text = f"{ex_name}: {ex_desc}"

            nlp = compute_name_similarity(product_name, ex_name, text1=new_text, text2=ex_text)
            nlp_score = nlp["combined_score"]

            gemini_result: dict[str, Any] = {}
            if nlp_score >= 30:
                try:
                    gemini_result = _detect_risk_fn(text1=new_text, text2=ex_text)
                except Exception as gemini_err:
                    logger.warning("Gemini risk call failed for '%s': %s", ex_name, gemini_err)

            flags = _regulatory_flags(gemini_result)
            risk = compute_risk_score(
                name_score=nlp_score, packaging_score=None, regulatory_flags=flags
            )

            if nlp_score >= 30:
                similar_products.append(
                    {
                        "name": ex_name,
                        "similarity_score": round(nlp_score, 1),
                        "overall_risk_score": risk["overall_score"],
                        "risk_level": nlp["risk_level"],
                        "nlp_similarity": nlp,
                        "regulatory_flags": flags,
                        "gemini_analysis": gemini_result.get("analysis", ""),
                        "concerns": gemini_result.get("concerns", []),
                        "risk_explanation": risk["explanation"],
                    }
                )
                max_risk_score = max(max_risk_score, nlp_score)

        similar_products.sort(key=lambda p: p["similarity_score"], reverse=True)

        if max_risk_score >= 75:
            risk_level = "high"
        elif max_risk_score >= 45:
            risk_level = "medium"
        else:
            risk_level = "low"

        recommendations: list[str] = []
        if similar_products:
            recommendations.append(
                f"Found {len(similar_products)} similar product(s) — "
                "review naming and packaging to avoid confusion."
            )
            if max_risk_score >= 75:
                recommendations.append(
                    "Consider an alternative product name before regulatory submission."
                )
        else:
            recommendations.append("No significant similarity detected.")

        result = {
            "success": True,
            "similar_products": similar_products or None,
            "risk_level": risk_level,
            "recommendations": recommendations,
            "error": None,
        }
        save_similarity_report(
            db,
            product_name=product_name,
            product_desc=product_desc,
            response=result,
        )
        return result

    except Exception:
        logger.exception("run_detect_similarity failed")
        raise
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Task 6: Packaging comparison (heaviest — OCR + vision + Gemini)
# ---------------------------------------------------------------------------


@celery_app.task(name="run_compare_packaging", bind=True)
def run_compare_packaging(
    self,
    image1_b64: str,
    image2_b64: str,
    content_type1: str | None,
    content_type2: str | None,
    name1: str,
    name2: str,
    desc1_override: str | None,
    desc2_override: str | None,
) -> dict[str, Any]:
    from app.nlp.similarity import compute_name_similarity
    from app.risk.scorer import compute_risk_score
    from app.services.label_compliance import check_label_compliance
    from app.services.ocr_service import extract_packaging_text
    from app.services.report_service import save_packaging_report

    bytes1 = base64.b64decode(image1_b64)
    bytes2 = base64.b64decode(image2_b64)
    db = _get_db()
    try:
        ocr1 = extract_packaging_text(bytes1, content_type1)
        ocr2 = extract_packaging_text(bytes2, content_type2)

        desc1 = (desc1_override or "").strip() or ocr1["raw_text"]
        desc2 = (desc2_override or "").strip() or ocr2["raw_text"]

        compliance1 = check_label_compliance(f"{name1}\n{desc1}")
        compliance2 = check_label_compliance(f"{name2}\n{desc2}")

        visual: dict[str, Any] | None = None
        try:
            from app.vision.similarity import compute_image_similarity

            visual = compute_image_similarity(bytes1, bytes2)
        except Exception as vis_err:
            logger.warning("Visual similarity failed: %s", vis_err)

        nlp = compute_name_similarity(
            name1,
            name2,
            text1=f"{name1} {desc1}",
            text2=f"{name2} {desc2}",
        )
        risk = compute_risk_score(
            name_score=nlp["combined_score"],
            packaging_score=visual["similarity_score"] if visual else 0.0,
        )

        if not desc1 or not desc2:
            result = {
                "success": False,
                "product1_ocr": ocr1,
                "product2_ocr": ocr2,
                "product1_compliance": compliance1,
                "product2_compliance": compliance2,
                "visual_similarity": visual,
                "risk_score": risk,
                "error": (
                    "OCR produced no text. " "Enter descriptions manually or use clearer images."
                ),
            }
            save_packaging_report(db, name1, name2, result)
            return result

        text_raw = _compare_products_fn(
            text1=f"{name1}: {desc1}",
            text2=f"{name2}: {desc2}",
        )
        fields = _comparison_from_result(text_raw)
        result = {
            "success": True,
            "product1_ocr": ocr1,
            "product2_ocr": ocr2,
            "product1_compliance": compliance1,
            "product2_compliance": compliance2,
            "visual_similarity": visual,
            "risk_score": risk,
            "error": None,
            **fields,
        }
        save_packaging_report(db, name1, name2, result)
        return result

    except Exception:
        logger.exception("run_compare_packaging failed")
        raise
    finally:
        db.close()
