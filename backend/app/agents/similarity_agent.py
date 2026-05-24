"""
Similarity Agent — detects LASA (Look-Alike Sound-Alike) risks.

Calls product_index directly (no LLM needed for vector search).
Output: {"lasa_risks": list, "risk_level": str, "entities": dict, "summary": str}
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)

_HIGH_SCORE = 0.50
_MEDIUM_SCORE = 0.25


def _score_risk(risks: list[dict[str, Any]]) -> str:
    if not risks:
        return "LOW"
    top = risks[0].get("score", 0)
    if top >= _HIGH_SCORE:
        return "HIGH"
    if top >= _MEDIUM_SCORE:
        return "MEDIUM"
    return "LOW"


def run_similarity_agent(
    product_name: str,
    description: str = "",
) -> dict[str, Any]:
    """
    Detect LASA risks for a product name against the registered product index.
    Returns structured risk assessment with similarity scores.
    """
    if not product_name or not product_name.strip():
        return {
            "lasa_risks": [],
            "risk_level": "UNKNOWN",
            "entities": {},
            "summary": "No product name provided.",
            "_steps": [],
        }

    steps = []
    lasa_risks: list[dict[str, Any]] = []
    entities: dict[str, Any] = {"product_name": product_name}

    # Semantic product search
    try:
        from app.vector.product_index import get_product_index

        index = get_product_index()
        if index and index.is_loaded:
            results = index.search(product_name, top_k=5)
            for r in results:
                score = r.get("score", 0)
                if score >= _MEDIUM_SCORE:
                    prod = r.get("product", {})
                    lasa_risks.append(
                        {
                            "name": prod.get("product_name", ""),
                            "score": round(score, 4),
                            "active_ingredient": prod.get("active_ingredient", ""),
                            "risk_reason": (
                                "High name similarity score"
                                if score >= _HIGH_SCORE
                                else "Moderate name similarity"
                            ),
                        }
                    )
            steps.append(
                {
                    "tool": "search_similar_products",
                    "input": {"query": product_name},
                    "output": f"{len(results)} results, " f"{len(lasa_risks)} above threshold",
                }
            )
        else:
            steps.append(
                {
                    "tool": "search_similar_products",
                    "input": {"query": product_name},
                    "output": "Index not available",
                }
            )
    except Exception as exc:
        logger.warning("Similarity: product search failed: %s", exc)

    # Basic entity extraction from description (no LLM needed)
    if description:
        import re

        strength_match = re.search(r"\b(\d+\s*(?:mg|ml|mcg|g))\b", description, re.I)
        if strength_match:
            entities["strength"] = strength_match.group(1)
        entities["description_preview"] = description[:100]

    risk_level = _score_risk(lasa_risks)
    summary = (
        f"LASA analysis for {product_name}: "
        f"{len(lasa_risks)} similar product(s) found. "
        f"Risk level: {risk_level}."
    )

    return {
        "lasa_risks": lasa_risks,
        "risk_level": risk_level,
        "entities": entities,
        "summary": summary,
        "_steps": steps,
    }
