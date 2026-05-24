"""
Multi-signal risk scorer for pharmaceutical LASA assessment.

Combines name similarity, packaging visual similarity, and regulatory flags
into a single weighted risk score with explainability.
"""
from typing import Any, Dict, List, Optional


def compute_risk_score(
    name_score: float,
    packaging_score: Optional[float] = None,
    regulatory_flags: Optional[List[str]] = None,
    *,
    name_weight: Optional[float] = None,
    packaging_weight: Optional[float] = None,
    regulatory_weight: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Compute a weighted LASA risk score.

    Args:
        name_score:       Name similarity score 0-100.
        packaging_score:  Packaging visual similarity score 0-100, or None when
                          no image is available. When None the packaging weight
                          is folded into the name weight so a strong name match
                          still produces a meaningful score.
        regulatory_flags: List of additional concern strings (same ingredient,
                          same dosage form, etc.). Each adds 20 pts to reg score.
        name_weight / packaging_weight / regulatory_weight:
                          Override the settings defaults (RISK_WEIGHT_*).

    Returns:
        Dict with overall_score, risk_level, recommendation,
        component_scores, weights, regulatory_flags, explanation.
    """
    from app.core.config import settings

    w_name = name_weight if name_weight is not None else settings.RISK_WEIGHT_NAME
    w_pkg = packaging_weight if packaging_weight is not None else settings.RISK_WEIGHT_PACKAGING
    w_reg = regulatory_weight if regulatory_weight is not None else settings.RISK_WEIGHT_REGULATORY

    flags = regulatory_flags or []
    reg_score = min(100.0, len(flags) * 20.0)

    if packaging_score is None:
        # No image data — redistribute packaging weight to name so a high
        # name score is not artificially diluted by a zero packaging signal.
        effective_w_name = w_name + w_pkg
        effective_pkg_score = 0.0
        effective_w_pkg = 0.0
    else:
        effective_w_name = w_name
        effective_pkg_score = packaging_score
        effective_w_pkg = w_pkg

    overall = (
        effective_w_name * name_score
        + effective_w_pkg * effective_pkg_score
        + w_reg * reg_score
    )
    overall = round(min(100.0, max(0.0, overall)), 1)

    if overall >= 75:
        risk_level = "high"
        recommendation = (
            "High LASA risk — rename the product or redesign packaging "
            "before regulatory submission."
        )
    elif overall >= 45:
        risk_level = "medium"
        recommendation = (
            "Moderate similarity — conduct a detailed human review and "
            "consider label differentiation."
        )
    else:
        risk_level = "low"
        recommendation = "Low similarity risk — standard regulatory review recommended."

    pkg_display = effective_pkg_score if packaging_score is not None else None
    explanation = (
        f"Name contributes "
        f"{round(effective_w_name * name_score, 1)} pts "
        f"(score={name_score}, weight={effective_w_name}); "
        + (
            f"Packaging contributes "
            f"{round(effective_w_pkg * effective_pkg_score, 1)} pts "
            f"(score={effective_pkg_score}, weight={effective_w_pkg}); "
            if packaging_score is not None
            else "No packaging image (weight redistributed to name); "
        )
        + f"Regulatory flags contribute {round(w_reg * reg_score, 1)} pts "
        f"({len(flags)} flag(s), weight={w_reg})."
    )
    if flags:
        explanation += " Flags: " + ", ".join(flags) + "."

    return {
        "overall_score": overall,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "component_scores": {
            "name": round(name_score, 1),
            "packaging": round(effective_pkg_score, 1),
            "regulatory": round(reg_score, 1),
        },
        "weights": {
            "name": effective_w_name,
            "packaging": effective_w_pkg,
            "regulatory": w_reg,
        },
        "regulatory_flags": flags,
        "explanation": explanation,
    }
