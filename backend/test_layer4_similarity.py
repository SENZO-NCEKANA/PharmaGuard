"""
Layer 4 — Similarity engine test.

Checks (in order):
  1. Imports clean
  2. Fuzzy score — built-in fallback, no external deps assumed
  3. Phonetic score — jellyfish (graceful if absent)
  4. compute_name_similarity — output shape, thresholds, LASA pair
  5. compute_risk_score — weight logic, risk levels, regulatory flags
  6. ProductIndex — build + search in a temporary folder (skipped if no sentence model)

Run:
  cd backend
  ./venv/bin/python test_layer4_similarity.py
"""

import os
import sys
import tempfile
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(__file__))

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
SKIP = "\033[33mSKIP\033[0m"
INFO = "\033[34mINFO\033[0m"
failures: list[tuple[str, str]] = []


def check(condition: bool, label: str, detail: str = "") -> None:
    if condition:
        print(f"  {PASS}  {label}")
    else:
        print(f"  {FAIL}  {label}  →  {detail}")
        failures.append((label, detail))


def skip(label: str, reason: str = "") -> None:
    suffix = f"  →  {reason}" if reason else ""
    print(f"  {SKIP}  {label}{suffix}")


def info(label: str, detail: str = "") -> None:
    suffix = f"  →  {detail}" if detail else ""
    print(f"  {INFO}  {label}{suffix}")


print("\n══════════════════════════════════════")
print("  Layer 4 — Similarity engine checks")
print("══════════════════════════════════════\n")

# ---------------------------------------------------------------------------
# 1. Imports
# ---------------------------------------------------------------------------
print("[ 1 ] Imports")
imports_ok = False
try:
    from app.core.config import settings
    from app.nlp.similarity import (
        compute_name_similarity,
        _phonetic_score,
        _fuzzy_score,
    )
    from app.risk.scorer import compute_risk_score
    from app.vector.product_index import ProductIndex
    print(f"  {PASS}  app.nlp.similarity imports cleanly")
    print(f"  {PASS}  app.risk.scorer imports cleanly")
    print(f"  {PASS}  app.vector.product_index imports cleanly")
    imports_ok = True
except Exception as exc:
    print(f"  {FAIL}  Import failed  →  {exc}")
    failures.append(("Imports", str(exc)))

# ---------------------------------------------------------------------------
# 2. Fuzzy score — works with built-in fallback, no Levenshtein required
# ---------------------------------------------------------------------------
print("\n[ 2 ] Fuzzy score")
if imports_ok:
    check(
        _fuzzy_score("panado", "panado") == 1.0,
        "Identical names → fuzzy 1.0",
        str(_fuzzy_score("panado", "panado")),
    )
    check(
        _fuzzy_score("", "") == 1.0,
        "Both empty → fuzzy 1.0",
        str(_fuzzy_score("", "")),
    )
    check(
        _fuzzy_score("aspirin", "") == 0.0,
        "Non-empty vs empty → fuzzy 0.0",
        str(_fuzzy_score("aspirin", "")),
    )
    diff = _fuzzy_score("aspirin", "metformin")
    check(
        diff < 0.5,
        "Completely different names → fuzzy < 0.5",
        f"got {diff}",
    )
    lasa = _fuzzy_score("panado", "panadol")
    check(
        lasa > 0.5,
        "Known LASA pair 'panado'/'panadol' → fuzzy > 0.5",
        f"got {lasa}",
    )
    info("Fuzzy LASA score (panado/panadol)", str(round(lasa, 3)))

# ---------------------------------------------------------------------------
# 3. Phonetic score — jellyfish (graceful if absent)
# ---------------------------------------------------------------------------
print("\n[ 3 ] Phonetic score")
if imports_ok:
    try:
        import jellyfish  # noqa: F401
        jellyfish_ok = True
        info("jellyfish", "installed")
    except ImportError:
        jellyfish_ok = False
        info("jellyfish", "NOT installed — phonetic checks run in degraded mode")

    ph_identical = _phonetic_score("panado", "panado")
    if jellyfish_ok:
        check(
            ph_identical == 1.0,
            "Identical names → phonetic 1.0",
            str(ph_identical),
        )
    else:
        check(
            ph_identical == 0.0,
            "jellyfish absent → phonetic returns 0.0 (graceful)",
            str(ph_identical),
        )

    ph_lasa = _phonetic_score("panado", "panadol")
    if jellyfish_ok:
        check(
            ph_lasa > 0.4,
            "LASA pair 'panado'/'panadol' → phonetic > 0.4",
            f"got {ph_lasa}",
        )
        info("Phonetic LASA score (panado/panadol)", str(round(ph_lasa, 3)))

    ph_diff = _phonetic_score("aspirin", "metformin")
    if jellyfish_ok:
        check(
            ph_diff < 0.7,
            "Different names 'aspirin'/'metformin' → phonetic < 0.7",
            f"got {ph_diff}",
        )

    # Graceful on empty input
    try:
        _phonetic_score("", "")
        check(True, "Handles empty strings without crash")
    except Exception as exc:
        check(False, "Handles empty strings without crash", str(exc))

# ---------------------------------------------------------------------------
# 4. compute_name_similarity — output shape and risk thresholds
# ---------------------------------------------------------------------------
print("\n[ 4 ] compute_name_similarity")
if imports_ok:
    REQUIRED_KEYS = {
        "name1", "name2", "phonetic_score", "fuzzy_score",
        "semantic_score", "combined_score", "risk_level",
    }

    # Shape check
    result = compute_name_similarity("Panado", "Panadol")
    missing = REQUIRED_KEYS - set(result.keys())
    check(not missing, "Result has all required keys", f"missing: {missing}")

    # Scores in range
    for key in ("phonetic_score", "fuzzy_score", "combined_score"):
        val = result.get(key, -1)
        check(
            isinstance(val, (int, float)) and 0 <= val <= 100,
            f"{key} in 0–100 range",
            f"got {val}",
        )
    sem = result.get("semantic_score")
    if sem is not None:
        check(0 <= sem <= 100, "semantic_score in 0–100 range", f"got {sem}")
    else:
        info("semantic_score", "None (sentence-transformers not loaded yet)")

    # Identical names → high risk
    same = compute_name_similarity("Aspirin 500mg", "Aspirin 500mg")
    check(
        same["combined_score"] >= 75,
        "Identical names → combined_score >= 75",
        f"got {same['combined_score']}",
    )
    check(
        same["risk_level"] == "high",
        "Identical names → risk_level 'high'",
        same["risk_level"],
    )

    # Very different names → low risk
    diff_r = compute_name_similarity("Aspirin", "Metformin")
    check(
        diff_r["combined_score"] < 60,
        "Very different names → combined_score < 60",
        f"got {diff_r['combined_score']}",
    )

    # Known LASA pair
    lasa_r = compute_name_similarity("Panado", "Panadol")
    check(
        lasa_r["risk_level"] in ("medium", "high"),
        "LASA pair 'Panado'/'Panadol' → risk medium or high",
        lasa_r["risk_level"],
    )
    info(
        "LASA pair result",
        f"combined={lasa_r['combined_score']} risk={lasa_r['risk_level']}",
    )

# ---------------------------------------------------------------------------
# 5. compute_risk_score — weight logic and risk thresholds
# ---------------------------------------------------------------------------
print("\n[ 5 ] compute_risk_score")
if imports_ok:
    # Use explicit weight overrides so thresholds are settings-independent.
    # name_weight=1.0 means the name score IS the overall score.
    hr = compute_risk_score(80, name_weight=1.0, packaging_weight=0.0, regulatory_weight=0.0)
    check(hr["risk_level"] == "high", "name=80 (w=1.0) → risk 'high'", hr["risk_level"])
    check(
        hr["overall_score"] >= 75,
        "name=80 (w=1.0) → overall >= 75",
        str(hr["overall_score"]),
    )

    mr = compute_risk_score(60, name_weight=1.0, packaging_weight=0.0, regulatory_weight=0.0)
    check(mr["risk_level"] == "medium", "name=60 (w=1.0) → risk 'medium'", mr["risk_level"])

    lr = compute_risk_score(20, name_weight=1.0, packaging_weight=0.0, regulatory_weight=0.0)
    check(lr["risk_level"] == "low", "name=20 (w=1.0) → risk 'low'", lr["risk_level"])

    # packaging_score=None → weight folds into name (uses real settings weights)
    no_pkg = compute_risk_score(100, packaging_score=None)
    check(
        no_pkg["weights"]["packaging"] == 0.0,
        "packaging_score=None → packaging weight == 0.0",
        str(no_pkg["weights"]["packaging"]),
    )
    # effective_w_name == name_weight + packaging_weight from settings
    from app.core.config import settings as _s
    expected_w = _s.RISK_WEIGHT_NAME + _s.RISK_WEIGHT_PACKAGING
    check(
        abs(no_pkg["weights"]["name"] - expected_w) < 0.001,
        f"packaging_score=None → name weight == {expected_w}",
        str(no_pkg["weights"]["name"]),
    )

    # packaging_score provided
    with_pkg = compute_risk_score(80, packaging_score=50)
    check(
        with_pkg["weights"]["packaging"] > 0,
        "packaging_score=50 → packaging weight > 0",
        str(with_pkg["weights"]["packaging"]),
    )

    # Regulatory flags — 3 flags → reg_score == 60
    flagged = compute_risk_score(
        50,
        regulatory_flags=["same_ingredient", "same_dosage", "same_strength"],
    )
    check(
        flagged["component_scores"]["regulatory"] == 60.0,
        "3 regulatory flags → reg_score == 60",
        str(flagged["component_scores"]["regulatory"]),
    )

    # Explanation present and non-empty
    check(
        isinstance(hr.get("explanation"), str) and len(hr["explanation"]) > 10,
        "explanation is a non-empty string",
        repr(hr.get("explanation")),
    )

# ---------------------------------------------------------------------------
# 6. ProductIndex — build + search in a temporary folder
# ---------------------------------------------------------------------------
print("\n[ 6 ] ProductIndex build & search")
if imports_ok:
    try:
        from sentence_transformers import SentenceTransformer  # noqa: F401
        st_ok = True
        info("sentence-transformers", "installed")
    except ImportError:
        st_ok = False
        info("sentence-transformers", "NOT installed — skipping build/search checks")

    if st_ok:
        # Synthetic products using SimpleNamespace (no DB needed)
        products = [
            SimpleNamespace(
                id=i,
                product_name=name,
                active_ingredient=ai,
                strength=strength,
                manufacturer="TestCorp",
            )
            for i, (name, ai, strength) in enumerate([
                ("Panado 500mg", "Paracetamol", "500mg"),
                ("Panadol Extra", "Paracetamol", "500mg"),
                ("Aspirin 100mg", "Acetylsalicylic Acid", "100mg"),
                ("Metformin 850mg", "Metformin HCl", "850mg"),
                ("Ibuprofen 400mg", "Ibuprofen", "400mg"),
            ])
        ]

        # build() saves the index to disk. Use a temporary folder, so that these
        # samples don't replace the real search index.
        tmp = tempfile.TemporaryDirectory()
        settings.FAISS_INDEX_PATH = os.path.join(tmp.name, "index")

        idx = ProductIndex()
        try:
            count = idx.build(products)
            check(count == len(products), f"build() returns count {len(products)}", str(count))
            check(idx.is_loaded, "is_loaded == True after build", "False")
            check(idx.size == len(products), f"size == {len(products)}", str(idx.size))

            results = idx.search("Panado 500mg", top_k=3)
            check(isinstance(results, list), "search() returns a list", type(results).__name__)
            check(len(results) > 0, "search() returned at least one result", "empty list")

            if results:
                top = results[0]
                check(
                    "score" in top and "product" in top,
                    "Result has 'score' and 'product' keys",
                    str(top.keys()),
                )
                check(
                    0.0 <= top["score"] <= 1.0,
                    f"Top score in [0, 1]: {top['score']}",
                    str(top["score"]),
                )
                info(
                    "Top search result",
                    f"{top['product']['product_name']}  score={top['score']}",
                )
        except Exception as exc:
            print(f"  {FAIL}  ProductIndex build/search  →  {exc}")
            failures.append(("ProductIndex", str(exc)))
    else:
        skip("ProductIndex build", "sentence-transformers not installed")
        skip("ProductIndex search", "sentence-transformers not installed")

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 4 checks passed.\n")
    print("  ✓ Similarity engine is operational. Ready for Layer 5 (RAG).")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above before moving to Layer 5.")
    sys.exit(1)
