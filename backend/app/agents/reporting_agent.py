"""
Reporting Agent — synthesizes specialist findings into a risk report.

Uses ONE Gemini call for narrative synthesis. format_risk_report is
deterministic markdown formatting (no LLM). Falls back to the deterministic
report if the LLM call fails.
Output: {"risk_level": str, "report": str, "summary": str}
"""
import json
import logging
import threading
from typing import Any, Dict, Optional

from langchain.agents import AgentExecutor
from langchain_core.tools import tool

from app.agents.base import (
    build_agent_executor,
    format_steps,
    parse_json_output,
)

logger = logging.getLogger(__name__)

_reporting_executor: Optional[AgentExecutor] = None
_reporting_lock = threading.Lock()

_RISK_ORDER = {
    "HIGH": 3, "MEDIUM": 2, "LOW": 1,
    "UNKNOWN": 0, "ERROR": 0, "n/a": 0,
}


def _overall_risk(compliance: str, similarity: str) -> str:
    score = max(
        _RISK_ORDER.get(compliance.upper(), 0),
        _RISK_ORDER.get(similarity.upper(), 0),
    )
    return {3: "HIGH", 2: "MEDIUM", 1: "LOW"}.get(score, "UNKNOWN")


@tool
def format_risk_report(findings_json: str) -> str:
    """
    Format combined OCR / Compliance / Similarity findings into a
    structured markdown Regulatory Risk Report. Input must be a JSON
    string with keys: ocr, compliance, similarity.
    """
    try:
        findings = json.loads(findings_json)
    except (json.JSONDecodeError, ValueError):
        return "Error: findings_json is not valid JSON."

    ocr = findings.get("ocr", {})
    compliance = findings.get("compliance", {})
    similarity = findings.get("similarity", {})

    overall = _overall_risk(
        compliance.get("risk_level", "UNKNOWN"),
        similarity.get("risk_level", "UNKNOWN"),
    )

    entities = similarity.get("entities", {})
    product = entities.get("product_name", "Unknown Product")
    missing = compliance.get("missing", [])
    lasa = similarity.get("lasa_risks", [])
    regs = compliance.get("regulations_cited", [])

    lines = [
        "## Regulatory Risk Report",
        f"**Product**: {product}",
        f"**Overall Risk Level**: {overall}",
        "",
        "### OCR Extraction",
        f"- Quality: {ocr.get('quality', 'n/a')}",
        f"- Notes: {ocr.get('notes', 'N/A')}",
        "",
        "### Compliance Assessment",
        f"- Risk Level: {compliance.get('risk_level', 'UNKNOWN')}",
        (
            "- Missing fields: " + ", ".join(missing)
            if missing else "- All required label fields present"
        ),
    ]

    if regs:
        lines += ["", "**Regulations cited:**"]
        lines += [f"  - {r[:180]}" for r in regs[:3]]

    lines += [
        "",
        "### LASA Risk Assessment",
        f"- Risk Level: {similarity.get('risk_level', 'UNKNOWN')}",
    ]
    if lasa:
        lines.append("- Similar products found:")
        for r in lasa[:5]:
            name = r.get("name", "?")
            score = r.get("score", 0)
            reason = r.get("risk_reason", "")
            lines.append(
                f"  - {name} (score: {score:.3f}) — {reason}"
            )
    else:
        lines.append("- No significant LASA risks detected")

    lines += ["", "### Recommendations"]
    if missing:
        lines.append(
            "- Add missing label fields: "
            + ", ".join(missing[:4])
        )
    if lasa:
        top = lasa[0].get("name", "similar product")
        lines.append(
            f"- Review product name to reduce confusion with {top}."
        )
    if overall == "LOW":
        lines.append(
            "- No critical issues. Routine review recommended."
        )

    comp_summary = compliance.get("summary", "")
    sim_summary = similarity.get("summary", "")
    summary = comp_summary or sim_summary
    if summary:
        lines += ["", "### Summary", summary]

    return "\n".join(lines)


_REPORTING_PROMPT = """\
You are the Reporting Agent for PharmaGuard. Synthesize findings from
OCR, Compliance, and Similarity agents into a final risk report.

Steps:
1. Call format_risk_report with the findings JSON
   (keys: ocr, compliance, similarity).
2. Determine overall RISK LEVEL (highest of compliance and similarity).
3. Return ONLY a valid JSON object:
   {{
     "risk_level": "LOW|MEDIUM|HIGH",
     "report": "<full markdown report from format_risk_report>",
     "summary": "<one sentence executive summary>"
   }}

Never name specific regulatory authorities.
"""


def _get_reporting_executor() -> AgentExecutor:
    """Return cached reporting executor, building it once on first call."""
    global _reporting_executor
    if _reporting_executor is not None:
        return _reporting_executor
    with _reporting_lock:
        if _reporting_executor is None:
            _reporting_executor = build_agent_executor(
                system_prompt=_REPORTING_PROMPT,
                tools=[format_risk_report],
                max_iterations=4,
            )
    return _reporting_executor


def run_reporting_agent(findings: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run ONE Gemini call to synthesize the final structured risk report.
    Falls back to deterministic formatting if LLM is unavailable.
    """
    try:
        executor = _get_reporting_executor()
        payload = json.dumps(findings, ensure_ascii=False)
        raw = executor.invoke({
            "input": (
                "Synthesize these agent findings into a risk report:\n"
                + payload
            )
        })
        result = parse_json_output(raw.get("output", ""))
        result["_steps"] = format_steps(
            raw.get("intermediate_steps") or []
        )
        return result

    except Exception as exc:
        logger.exception("Reporting Agent failed — using fallback")
        fallback = format_risk_report.func(
            json.dumps(findings, ensure_ascii=False)
        )
        c_risk = findings.get("compliance", {}).get(
            "risk_level", "UNKNOWN"
        )
        s_risk = findings.get("similarity", {}).get(
            "risk_level", "UNKNOWN"
        )
        return {
            "risk_level": _overall_risk(c_risk, s_risk),
            "report": fallback,
            "summary": f"Report generated (LLM unavailable: {exc})",
            "_steps": [],
        }
