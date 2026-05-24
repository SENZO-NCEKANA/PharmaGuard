"""
Heuristic label compliance checker for packaging OCR text.
"""
import re
from typing import Any, Dict, List, Optional, TypedDict


class ComplianceRule(TypedDict):
    id: str
    label: str
    patterns: List[str]


REQUIRED_LABELING: List[ComplianceRule] = [
    {
        "id": "active_ingredient",
        "label": "Active ingredient declaration",
        "patterns": [
            r"paracetamol",
            r"acetaminophen",
            r"active\s+ingredient",
            r"\d+\s*mg",
        ],
    },
    {
        "id": "dosage_instructions",
        "label": "Dosage instructions",
        "patterns": [r"tablet", r"dose", r"dosage", r"\btake\b", r"every"],
    },
    {
        "id": "warning_statements",
        "label": "Warning statements",
        "patterns": [r"warning", r"caution", r"do\s+not"],
    },
    {
        "id": "storage_instructions",
        "label": "Storage instructions",
        "patterns": [r"\bstore\b", r"storage", r"cool", r"\bdry\b", r"°"],
    },
    {
        "id": "manufacturer_info",
        "label": "Manufacturer information",
        "patterns": [r"manufactur", r"pharma", r"made\s+by", r"\bmfg\b"],
    },
    {
        "id": "batch_expiry",
        "label": "Batch and expiry details",
        "patterns": [r"\blot\b", r"batch", r"\bexp\b", r"expiry"],
    },
]

PARACETAMOL_SAFETY: List[ComplianceRule] = [
    {
        "id": "liver_damage",
        "label": "Serious liver damage",
        "patterns": [r"liver", r"hepatotoxic"],
    },
    {
        "id": "overdose",
        "label": "Overdose",
        "patterns": [r"overdose", r"exceed"],
    },
    {
        "id": "allergic_reactions",
        "label": "Allergic reactions",
        "patterns": [r"allerg"],
    },
    {
        "id": "interaction_risks",
        "label": "Medication interaction risks",
        "patterns": [r"interact", r"other\s+medicine"],
    },
]


def _normalize(text: str) -> str:
    return text.lower().strip()


def _matches_any(text: str, patterns: List[str]) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


def _is_paracetamol_product(text: str) -> bool:
    return _matches_any(text, [r"paracetamol", r"acetaminophen"])


def _evaluate_rules(text: str, rules: List[ComplianceRule]) -> List[Dict[str, str]]:
    normalized = _normalize(text)
    items: List[Dict[str, str]] = []
    for rule in rules:
        found = _matches_any(normalized, rule["patterns"])
        items.append(
            {
                "id": rule["id"],
                "label": rule["label"],
                "status": "found" if found else "missing",
            }
        )
    return items


def _build_summary(items: List[Dict[str, str]]) -> Dict[str, int]:
    found = sum(1 for i in items if i["status"] == "found")
    missing = sum(1 for i in items if i["status"] == "missing")
    return {"found": found, "missing": missing, "total": len(items)}


def check_label_compliance(text: str) -> Dict[str, Any]:
    """
    Check OCR or description text against required labeling and paracetamol safety rules.
    """
    normalized = _normalize(text)
    required_labeling = _evaluate_rules(normalized, REQUIRED_LABELING)

    safety_warnings: Optional[List[Dict[str, str]]] = None
    if _is_paracetamol_product(normalized):
        safety_warnings = _evaluate_rules(normalized, PARACETAMOL_SAFETY)

    all_items = list(required_labeling)
    if safety_warnings:
        all_items.extend(safety_warnings)

    summary = _build_summary(all_items)

    return {
        "required_labeling": required_labeling,
        "safety_warnings": safety_warnings,
        "summary": summary,
    }
