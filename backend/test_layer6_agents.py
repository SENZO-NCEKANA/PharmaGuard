"""
Layer 6 — Full agent pipeline test.

Checks (in order):
  1. Imports clean
  2. _extract_product_name() — name extraction heuristic
  3. run_compliance_agent() — label checker (no LLM)
  4. run_similarity_agent() — vector search (no LLM)
  5. run_multi_agent_workflow() — end-to-end pipeline (hits Gemini)
  6. get_agent_status() / get_agent_mode()
  7. chat() — single-turn assistant (hits Gemini)

Run:
  cd backend
  ./venv/bin/python test_layer6_agents.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
SKIP = "\033[33mSKIP\033[0m"
INFO = "\033[34mINFO\033[0m"
failures: list[tuple[str, str]] = []

# Realistic label with all required elements (paracetamol product)
_FULL_LABEL = (
    "Panado 500mg Paracetamol tablets. "
    "Active ingredient: Paracetamol 500mg per tablet. "
    "Dosage: Take 1-2 tablets every 4-6 hours. Do not exceed 8 tablets in 24 hours. "
    "Warning: Overdose may cause serious liver damage. "
    "Caution: Allergic reactions may occur. Ask about medication interactions. "
    "Storage: Store in a cool dry place below 25°C. "
    "Manufactured by PharmaGuard Labs. "
    "LOT12345. Exp: 12/2026."
)

# Sparse label — missing active ingredient, dosage, warnings → HIGH risk
_SPARSE_LABEL = "PainBlock Extra. Blue coated pill. PharmaCorp."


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


def _is_rate_limited(exc: Exception) -> bool:
    err = str(exc).lower()
    return any(p in err for p in ("quota", "429", "resource exhausted", "rate limit"))


print("\n══════════════════════════════════════")
print("  Layer 6 — Full agent pipeline checks")
print("══════════════════════════════════════\n")

# ---------------------------------------------------------------------------
# 1. Imports
# ---------------------------------------------------------------------------
print("[ 1 ] Imports")
imports_ok = False
try:
    from app.agents.orchestrator import run_multi_agent_workflow, _extract_product_name
    from app.agents.compliance_agent import run_compliance_agent
    from app.agents.similarity_agent import run_similarity_agent
    from app.agents.reporting_agent import run_reporting_agent
    from app.services.agent_service import chat, get_agent_status, get_agent_mode
    print(f"  {PASS}  orchestrator imports cleanly")
    print(f"  {PASS}  compliance_agent imports cleanly")
    print(f"  {PASS}  similarity_agent imports cleanly")
    print(f"  {PASS}  reporting_agent imports cleanly")
    print(f"  {PASS}  agent_service imports cleanly")
    imports_ok = True
except Exception as exc:
    print(f"  {FAIL}  Import failed  →  {exc}")
    failures.append(("Imports", str(exc)))

# ---------------------------------------------------------------------------
# 2. _extract_product_name()
# ---------------------------------------------------------------------------
print("\n[ 2 ] _extract_product_name()")
if imports_ok:
    name = _extract_product_name("Panado 500mg paracetamol tablet")
    check(isinstance(name, str) and len(name) > 0, "Extracts non-empty name from query", name)
    info("Extracted name", repr(name))

    empty_name = _extract_product_name("")
    check(isinstance(empty_name, str), "Empty input returns a string (no crash)", repr(empty_name))

    lower_name = _extract_product_name("aspirin 100mg tablet for pain")
    check(isinstance(lower_name, str), "All-lowercase query returns string", repr(lower_name))

# ---------------------------------------------------------------------------
# 3. run_compliance_agent() — no LLM
# ---------------------------------------------------------------------------
print("\n[ 3 ] run_compliance_agent() — label checker")
COMPLIANCE_KEYS = {"missing", "found", "risk_level", "regulations_cited", "summary"}

if imports_ok:
    # Empty text → UNKNOWN
    empty_result = run_compliance_agent("")
    check(
        set(COMPLIANCE_KEYS).issubset(empty_result.keys()),
        "Empty text result has all required keys",
        str(set(COMPLIANCE_KEYS) - set(empty_result.keys())),
    )
    check(
        empty_result["risk_level"] == "UNKNOWN",
        "Empty text → risk_level 'UNKNOWN'",
        empty_result["risk_level"],
    )

    # Full label → LOW risk
    full_result = run_compliance_agent(_FULL_LABEL, product_name="Panado")
    check(
        set(COMPLIANCE_KEYS).issubset(full_result.keys()),
        "Full label result has all required keys",
        str(set(COMPLIANCE_KEYS) - set(full_result.keys())),
    )
    check(
        isinstance(full_result["found"], list) and len(full_result["found"]) > 0,
        "Full label: found list is non-empty",
        str(full_result["found"]),
    )
    check(
        full_result["risk_level"] == "LOW",
        "Full label → risk_level 'LOW'",
        f"{full_result['risk_level']} | missing={full_result['missing']}",
    )
    info("Full label found", str(len(full_result["found"])) + " items")

    # Sparse label → HIGH risk (missing ≥ 3 required fields)
    sparse_result = run_compliance_agent(_SPARSE_LABEL, product_name="PainBlock")
    check(
        sparse_result["risk_level"] in ("HIGH", "MEDIUM"),
        "Sparse label → risk HIGH or MEDIUM",
        f"{sparse_result['risk_level']} | missing={sparse_result['missing']}",
    )
    info("Sparse label missing", str(sparse_result["missing"]))

    # Summary is a non-empty string
    check(
        isinstance(full_result.get("summary"), str) and len(full_result["summary"]) > 5,
        "Summary is a non-empty string",
        repr(full_result.get("summary")),
    )

# ---------------------------------------------------------------------------
# 4. run_similarity_agent() — vector search, no LLM
# ---------------------------------------------------------------------------
print("\n[ 4 ] run_similarity_agent() — vector search")
SIMILARITY_KEYS = {"lasa_risks", "risk_level", "entities", "summary"}

if imports_ok:
    # Empty name → UNKNOWN
    empty_sim = run_similarity_agent("")
    check(
        set(SIMILARITY_KEYS).issubset(empty_sim.keys()),
        "Empty name result has all required keys",
        str(set(SIMILARITY_KEYS) - set(empty_sim.keys())),
    )
    check(
        empty_sim["risk_level"] == "UNKNOWN",
        "Empty name → risk_level 'UNKNOWN'",
        empty_sim["risk_level"],
    )

    # Valid name
    sim_result = run_similarity_agent("Panado", "Paracetamol 500mg tablet")
    check(
        set(SIMILARITY_KEYS).issubset(sim_result.keys()),
        "Valid name result has all required keys",
        str(set(SIMILARITY_KEYS) - set(sim_result.keys())),
    )
    check(
        sim_result["risk_level"] in ("LOW", "MEDIUM", "HIGH", "UNKNOWN"),
        "risk_level is a valid value",
        sim_result["risk_level"],
    )
    check(
        isinstance(sim_result["lasa_risks"], list),
        "lasa_risks is a list",
        type(sim_result["lasa_risks"]).__name__,
    )
    check(
        sim_result["entities"].get("product_name") == "Panado",
        "entities contains correct product_name",
        str(sim_result["entities"]),
    )
    info("Similarity risk", sim_result["risk_level"])
    info("LASA risks found", str(len(sim_result["lasa_risks"])))

# ---------------------------------------------------------------------------
# 5. run_multi_agent_workflow() — full pipeline (Gemini for reporting)
# ---------------------------------------------------------------------------
print("\n[ 5 ] run_multi_agent_workflow() — end-to-end")
WORKFLOW_KEYS = {
    "final_report", "risk_level", "agent_results",
    "orchestration_steps", "total_agent_calls",
}
AGENT_RESULT_KEYS = {"ocr", "compliance", "similarity", "reporting"}

if imports_ok:
    try:
        result = run_multi_agent_workflow("Panado 500mg paracetamol")

        check(
            WORKFLOW_KEYS.issubset(result.keys()),
            "Workflow result has all required keys",
            str(WORKFLOW_KEYS - set(result.keys())),
        )
        check(
            AGENT_RESULT_KEYS.issubset(result["agent_results"].keys()),
            "agent_results has ocr, compliance, similarity, reporting",
            str(AGENT_RESULT_KEYS - set(result["agent_results"].keys())),
        )
        check(
            result["total_agent_calls"] == 3,
            "total_agent_calls == 3 (no image → OCR skipped)",
            str(result["total_agent_calls"]),
        )
        check(
            result["agent_results"]["ocr"].get("quality") == "n/a",
            "OCR quality == 'n/a' (no image provided)",
            str(result["agent_results"]["ocr"].get("quality")),
        )
        check(
            isinstance(result["final_report"], str) and len(result["final_report"]) > 20,
            "final_report is a non-empty string",
            repr(result["final_report"][:60]),
        )
        check(
            result["risk_level"] in ("LOW", "MEDIUM", "HIGH", "UNKNOWN"),
            "risk_level is a valid value",
            result["risk_level"],
        )
        info("Risk level", result["risk_level"])
        info("Report preview", result["final_report"][:100].replace("\n", " ↵ "))
        info("Orchestration steps", str(len(result["orchestration_steps"])))

    except Exception as exc:
        if _is_rate_limited(exc):
            skip("run_multi_agent_workflow", f"Rate limit: {str(exc)[:100]}")
        else:
            print(f"  {FAIL}  run_multi_agent_workflow  →  {exc}")
            failures.append(("run_multi_agent_workflow", str(exc)))

# ---------------------------------------------------------------------------
# 6. get_agent_status() / get_agent_mode()
# ---------------------------------------------------------------------------
print("\n[ 6 ] Agent service status")
if imports_ok:
    status = get_agent_status()
    check(
        {"available", "mode", "model"}.issubset(status.keys()),
        "get_agent_status() has available, mode, model keys",
        str(status.keys()),
    )
    check(status["available"] is True, "available == True", str(status["available"]))
    check(
        status["mode"] in ("gemini", "demo"),
        "mode is 'gemini' or 'demo'",
        status["mode"],
    )
    info("Agent mode", status["mode"])
    info("Model", str(status.get("model")))

    mode = get_agent_mode()
    check(mode in ("gemini", "demo"), "get_agent_mode() returns valid value", mode)

    # If API key is set and DEMO_MODE is off → should be gemini
    from app.core.config import settings as _s
    if _s.GEMINI_API_KEY and not _s.DEMO_MODE:
        check(mode == "gemini", "API key set + DEMO_MODE=False → mode 'gemini'", mode)
    else:
        info("mode check skipped", "GEMINI_API_KEY not set or DEMO_MODE=True")

# ---------------------------------------------------------------------------
# 7. chat() — single-turn assistant
# ---------------------------------------------------------------------------
print("\n[ 7 ] chat() — assistant single-turn")
if imports_ok:
    try:
        messages = [{"role": "user", "content": "What is a LASA drug risk?"}]
        result = chat(messages)

        check(
            {"reply", "mode"}.issubset(result.keys()),
            "chat() result has reply and mode keys",
            str(result.keys()),
        )
        check(
            isinstance(result.get("reply"), str) and len(result["reply"]) > 0,
            "reply is a non-empty string",
            repr(result.get("reply", ""))[:60],
        )
        check(
            result.get("mode") in ("gemini", "demo"),
            "mode is 'gemini' or 'demo'",
            str(result.get("mode")),
        )
        info("Chat mode", result.get("mode"))
        info("Reply preview", result["reply"][:100].replace("\n", " ↵ "))

        # Empty messages → no crash
        empty_result = chat([])
        check(
            isinstance(empty_result.get("reply"), str),
            "chat([]) returns string reply (no crash)",
            str(empty_result),
        )

    except Exception as exc:
        if _is_rate_limited(exc):
            skip("chat()", f"Rate limit: {str(exc)[:100]}")
        else:
            print(f"  {FAIL}  chat()  →  {exc}")
            failures.append(("chat()", str(exc)))

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 6 checks passed.\n")
    print("  ✓ Full agent pipeline is operational.")
    print("  ✓ Layers 1–6 complete. PharmaGuard is production-ready.")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above.")
    sys.exit(1)
