"""
LASA (Look-Alike Sound-Alike) name similarity engine.

Combines three signals:
  - Phonetic  (jellyfish soundex + jaro-winkler)
  - Fuzzy     (Levenshtein character ratio)
  - Semantic  (sentence-transformers cosine, lazy-loaded)
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)

# Lazy global for sentence-transformer model
_sentence_model = None


# ---------------------------------------------------------------------------
# Individual signal functions
# ---------------------------------------------------------------------------


def _phonetic_score(name1: str, name2: str) -> float:
    """Soundex match + Jaro-Winkler combined into 0-1."""
    try:
        import jellyfish

        n1, n2 = name1.lower().strip(), name2.lower().strip()
        if not n1 or not n2:
            return 0.0

        sx_match = 1.0 if jellyfish.soundex(n1) == jellyfish.soundex(n2) else 0.0
        jw = jellyfish.jaro_winkler_similarity(n1, n2)
        return (sx_match + jw) / 2.0
    except ImportError:
        logger.warning("jellyfish not installed — phonetic scoring skipped")
        return 0.0


def _fuzzy_score(name1: str, name2: str) -> float:
    """Levenshtein character-level ratio (0-1)."""
    n1, n2 = name1.lower().strip(), name2.lower().strip()
    if not n1 and not n2:
        return 1.0
    if not n1 or not n2:
        return 0.0

    try:
        import Levenshtein  # python-Levenshtein

        return Levenshtein.ratio(n1, n2)
    except ImportError:
        pass

    try:
        from fuzzywuzzy import fuzz

        return fuzz.ratio(n1, n2) / 100.0
    except ImportError:
        pass

    # Minimal fallback: character-overlap ratio
    common = len(set(n1) & set(n2))
    return 2.0 * common / (len(n1) + len(n2))


def _get_sentence_model():
    global _sentence_model
    if _sentence_model is None:
        from sentence_transformers import SentenceTransformer

        from app.core.config import settings

        logger.info("Loading sentence-transformer: %s", settings.SENTENCE_TRANSFORMER_MODEL)
        _sentence_model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
    return _sentence_model


def _semantic_score(text1: str, text2: str):
    """Cosine similarity via sentence-transformers (0-1).

    Returns None when the model is not installed so the caller can
    redistribute its weight rather than silently pulling scores down.
    """
    try:
        import numpy as np

        model = _get_sentence_model()
        emb1, emb2 = model.encode([text1, text2])
        norm = np.linalg.norm(emb1) * np.linalg.norm(emb2)
        if norm == 0:
            return 0.0
        cos = float(np.dot(emb1, emb2) / norm)
        return max(0.0, min(1.0, cos))
    except ImportError:
        return None
    except Exception as exc:
        logger.warning("Semantic scoring failed: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def compute_name_similarity(
    name1: str,
    name2: str,
    text1: str = "",
    text2: str = "",
) -> dict[str, Any]:
    """
    Compute LASA similarity between two pharmaceutical product names.

    Args:
        name1 / name2: Product names — used for phonetic + fuzzy comparison.
        text1 / text2: Full texts (name + description) — used for semantic
                       comparison. Falls back to the names if empty.

    Returns:
        Dict with individual scores (0-100) and risk metadata.
    """
    phonetic = _phonetic_score(name1, name2)
    fuzzy = _fuzzy_score(name1, name2)
    semantic = _semantic_score(text1 or name1, text2 or name2)

    # When sentence-transformers is not installed semantic is None.
    # Redistribute its weight equally to phonetic and fuzzy so identical
    # names still score 100 instead of 70.
    if semantic is None:
        combined = 0.5 * phonetic + 0.5 * fuzzy
    else:
        combined = 0.35 * phonetic + 0.35 * fuzzy + 0.30 * semantic
    score = round(min(100.0, combined * 100.0), 1)

    if score >= 75:
        risk_level = "high"
    elif score >= 45:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "name1": name1,
        "name2": name2,
        "phonetic_score": round(phonetic * 100, 1),
        "fuzzy_score": round(fuzzy * 100, 1),
        "semantic_score": round(semantic * 100, 1) if semantic is not None else None,
        "combined_score": score,
        "risk_level": risk_level,
    }
