"""
Compliance Agent — checks label text against regulatory requirements.

Calls label_compliance and RAG retriever directly (no LLM needed).
Output: {"missing": list, "found": list, "risk_level": str,
         "regulations_cited": list, "summary": str}
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)

_RISK_ORDER = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}


def _score_risk(missing: list[str], found: list[str]) -> str:
    critical = {
        "active ingredient declaration",
        "dosage instructions",
        "warning statements",
        "serious liver damage",
        "overdose",
    }
    critical_missing = [m for m in missing if any(c in m.lower() for c in critical)]
    if critical_missing or len(missing) >= 3:
        return "HIGH"
    if missing:
        return "MEDIUM"
    return "LOW"


def run_compliance_agent(
    text: str,
    product_name: str = "",
) -> dict[str, Any]:
    """
    Check pharmaceutical label text for regulatory compliance.
    Returns structured assessment with risk level and regulations cited.
    """
    if not text or not text.strip():
        return {
            "missing": [],
            "found": [],
            "risk_level": "UNKNOWN",
            "regulations_cited": [],
            "summary": "No label text provided.",
            "_steps": [],
        }

    steps = []
    regulations_cited: list[str] = []
    missing: list[str] = []
    found: list[str] = []

    # Retrieve relevant regulations
    try:
        from app.rag.retriever import get_rag_context

        query = product_name or text[:100]
        regs = get_rag_context(query)
        if regs:
            # Extract first two cited items as short snippets
            for line in regs.splitlines():
                line = line.strip()
                if line and not line.startswith("["):
                    regulations_cited.append(line[:150])
                if len(regulations_cited) >= 2:
                    break
        steps.append(
            {
                "tool": "retrieve_regulations",
                "input": {"query": query},
                "output": regs[:300] if regs else "none",
            }
        )
    except Exception as exc:
        logger.warning("Compliance: regulation retrieval failed: %s", exc)

    # Check label compliance
    try:
        from app.services.label_compliance import (
            check_label_compliance as _check,
        )

        result = _check(text)
        for item in result.get("required_labeling", []):
            if item.get("status") == "missing":
                missing.append(item.get("label", ""))
            else:
                found.append(item.get("label", ""))
        for item in result.get("safety_warnings") or []:
            if item.get("status") == "missing":
                missing.append(item.get("label", ""))
            else:
                found.append(item.get("label", ""))
        steps.append(
            {
                "tool": "check_label_compliance",
                "input": {"text": text[:100]},
                "output": str(result.get("summary", {})),
            }
        )
    except Exception as exc:
        logger.warning("Compliance: label check failed: %s", exc)

    risk_level = _score_risk(missing, found)
    summary = (
        f"Label compliance check for {product_name or 'product'}: "
        f"{len(found)} fields present, {len(missing)} missing. "
        f"Risk level: {risk_level}."
    )

    return {
        "missing": missing,
        "found": found,
        "risk_level": risk_level,
        "regulations_cited": regulations_cited,
        "summary": summary,
        "_steps": steps,
    }
