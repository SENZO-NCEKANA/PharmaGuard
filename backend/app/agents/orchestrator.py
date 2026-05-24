"""
Orchestrator — Python pipeline coordinating four specialist agents.

Compliance and Similarity agents run concurrently (they are independent
after OCR). Reporting always runs last (needs both outputs).

Pipeline:
  1. OCR Agent         (if image provided)
  2. Compliance Agent  } run in parallel
  3. Similarity Agent  }
  4. Reporting Agent   (all findings combined)
"""
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional

from app.agents.compliance_agent import run_compliance_agent
from app.agents.ocr_agent import run_ocr_agent
from app.agents.reporting_agent import run_reporting_agent
from app.agents.similarity_agent import run_similarity_agent

logger = logging.getLogger(__name__)

_NO_IMAGE: Dict[str, Any] = {
    "extracted_text": "",
    "quality": "n/a",
    "notes": "No image provided.",
}


def _extract_product_name(query: str) -> str:
    """Best-effort product name extraction from a free-text query."""
    patterns = [
        (
            r"(?:product|medicine|drug|called|named|of)\s+"
            r"([A-Z][A-Za-z0-9\s\-]+?)"
            r"(?:\s+containing|\s+with|\s+for|\.|,|$)"
        ),
        r"\b([A-Z][a-z]+(?:\s+\d+\s*mg)?)\b",
    ]
    for pattern in patterns:
        m = re.search(pattern, query)
        if m:
            return m.group(1).strip()
    words = query.split()
    caps = [w for w in words[:6] if w and w[0].isupper() and len(w) > 2]
    return " ".join(caps[:2]) if caps else query[:40]


def _pop_steps(result: Dict[str, Any]) -> list:
    return result.pop("_steps", [])


def run_multi_agent_workflow(
    query: str,
    image_base64: Optional[str] = None,
    image_content_type: str = "image/jpeg",
) -> Dict[str, Any]:
    """
    Run all four specialist agents and return combined results.

    Returns:
        final_report        — markdown Regulatory Risk Report
        risk_level          — overall LOW / MEDIUM / HIGH
        agent_results       — per-agent structured outputs
        orchestration_steps — combined tool-call steps from all agents
        total_agent_calls   — number of specialist agents that ran
    """
    agent_results: Dict[str, Any] = {}
    all_steps: list = []
    agents_run = 0

    # Step 1 — OCR (only when image is provided)
    if image_base64 and image_base64.strip():
        logger.info("Multi-agent: OCR Agent")
        ocr = run_ocr_agent(image_base64, image_content_type)
        all_steps += [{"agent": "ocr", **s} for s in _pop_steps(ocr)]
        agent_results["ocr"] = ocr
        agents_run += 1
    else:
        agent_results["ocr"] = dict(_NO_IMAGE)

    extracted_text = (
        agent_results["ocr"].get("extracted_text", "").strip() or query
    )
    product_name = _extract_product_name(query)

    # Steps 2 + 3 — Compliance and Similarity in parallel
    logger.info(
        "Multi-agent: Compliance + Similarity (parallel, product='%s')",
        product_name,
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        cf = pool.submit(
            run_compliance_agent, extracted_text, product_name
        )
        sf = pool.submit(
            run_similarity_agent, product_name, extracted_text[:800]
        )
        compliance = cf.result()
        similarity = sf.result()

    all_steps += [{"agent": "compliance", **s} for s in _pop_steps(compliance)]
    all_steps += [{"agent": "similarity", **s} for s in _pop_steps(similarity)]
    agent_results["compliance"] = compliance
    agent_results["similarity"] = similarity
    agents_run += 2

    # Step 4 — Reporting
    logger.info("Multi-agent: Reporting Agent")
    reporting = run_reporting_agent(agent_results)
    all_steps += [{"agent": "reporting", **s} for s in _pop_steps(reporting)]
    agent_results["reporting"] = reporting
    agents_run += 1

    final_report = reporting.get("report") or reporting.get("raw", "")
    risk_level = reporting.get("risk_level", "UNKNOWN")

    return {
        "final_report": final_report,
        "risk_level": risk_level,
        "agent_results": agent_results,
        "orchestration_steps": all_steps,
        "total_agent_calls": agents_run,
    }
