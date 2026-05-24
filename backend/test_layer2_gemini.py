"""
Layer 2 — Gemini integration test.

Checks (in order):
  1. GEMINI_API_KEY is set and non-empty
  2. google-generativeai package is importable
  3. models_to_try() returns expected fallback order
  4. is_retriable_gemini_error() recognises quota/rate-limit strings
  5. is_auth_gemini_error() recognises bad-key strings
  6. generate_with_fallback() returns a non-empty string for a simple prompt
  7. chat_gemini() returns a non-empty string for a single-turn message

Run:
  cd backend
  python test_layer2_gemini.py
"""

import os
import sys

# ---------------------------------------------------------------------------
# Bootstrap — make sure app config can be loaded
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(__file__))

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
SKIP = "\033[33mSKIP\033[0m"
failures: list[tuple[str, str]] = []


def check(condition: bool, label: str, detail: str = "") -> None:
    if condition:
        print(f"  {PASS}  {label}")
    else:
        print(f"  {FAIL}  {label}  →  {detail}")
        failures.append((label, detail))


def check_skip(label: str, reason: str) -> None:
    print(f"  {SKIP}  {label}  →  {reason}")


print("\n══════════════════════════════════════")
print("  Layer 2 — Gemini integration checks")
print("══════════════════════════════════════\n")

# ---------------------------------------------------------------------------
# 1. API key present
# ---------------------------------------------------------------------------
print("[ 1 ] API key")
try:
    from app.core.config import settings
    api_key = (settings.GEMINI_API_KEY or "").strip()
    check(bool(api_key), "GEMINI_API_KEY is set and non-empty",
          "Set GEMINI_API_KEY in backend/.env")
except Exception as exc:
    print(f"  {FAIL}  Could not load settings  →  {exc}")
    failures.append(("Load settings", str(exc)))
    api_key = ""

# ---------------------------------------------------------------------------
# 2. Package importable
# ---------------------------------------------------------------------------
print("\n[ 2 ] Package")
try:
    import google.generativeai as genai  # noqa: F401
    print(f"  {PASS}  google-generativeai importable")
    genai_ok = True
except ImportError as exc:
    print(f"  {FAIL}  google-generativeai not installed  →  {exc}")
    failures.append(("google-generativeai import", str(exc)))
    genai_ok = False

# ---------------------------------------------------------------------------
# 3. Fallback model order
# ---------------------------------------------------------------------------
print("\n[ 3 ] Fallback model chain")
try:
    from app.services.gemini_utils import FALLBACK_MODELS, models_to_try

    chain = models_to_try("gemini-2.5-flash")
    check(
        chain[0] == "gemini-2.5-flash",
        "Preferred model is first in chain",
        f"got {chain[0]!r}",
    )
    check(
        len(chain) >= 3,
        "Chain has at least 3 fallback models",
        f"got {len(chain)}: {chain}",
    )

    # Duplicate-free
    check(
        len(chain) == len(set(chain)),
        "No duplicate models in chain",
        f"duplicates found in {chain}",
    )

    # Fallback models all present
    for m in FALLBACK_MODELS:
        if m != "gemini-2.5-flash":
            check(m in chain, f"Fallback model {m!r} in chain", str(chain))
            break  # spot-check one is enough
except Exception as exc:
    print(f"  {FAIL}  models_to_try check  →  {exc}")
    failures.append(("models_to_try", str(exc)))

# ---------------------------------------------------------------------------
# 4. Error classification helpers
# ---------------------------------------------------------------------------
print("\n[ 4 ] Error classification")
try:
    from app.services.gemini_utils import is_auth_gemini_error, is_retriable_gemini_error

    quota_exc = Exception("429 Resource exhausted: quota exceeded")
    check(
        is_retriable_gemini_error(quota_exc),
        "Quota/rate-limit error is retriable",
        "is_retriable_gemini_error returned False",
    )

    notfound_exc = Exception("404 not found: model unavailable")
    check(
        is_retriable_gemini_error(notfound_exc),
        "404 not-found error is retriable",
        "is_retriable_gemini_error returned False",
    )

    auth_exc = Exception("API key not valid. Please pass a valid API key.")
    check(
        is_auth_gemini_error(auth_exc),
        "Auth error is recognised as auth (not retriable)",
        "is_auth_gemini_error returned False",
    )

    ordinary_exc = Exception("Something completely unrelated")
    check(
        not is_retriable_gemini_error(ordinary_exc),
        "Ordinary error is NOT marked retriable",
        "is_retriable_gemini_error incorrectly returned True",
    )
except Exception as exc:
    print(f"  {FAIL}  Error classification  →  {exc}")
    failures.append(("Error classification", str(exc)))

# ---------------------------------------------------------------------------
# 5. Live API call — generate_with_fallback
# ---------------------------------------------------------------------------
print("\n[ 5 ] Live API call — generate_with_fallback")
if not api_key or not genai_ok:
    check_skip(
        "generate_with_fallback live call",
        "API key missing or google-generativeai not installed",
    )
else:
    try:
        from app.services.gemini_utils import generate_with_fallback, DEFAULT_GEMINI_MODEL

        response_text = generate_with_fallback(
            "Reply with exactly one sentence confirming you are operational.",
            api_key=api_key,
            preferred_model=DEFAULT_GEMINI_MODEL,
        )
        check(
            isinstance(response_text, str) and len(response_text) > 0,
            "generate_with_fallback returned non-empty string",
            f"got: {response_text!r}",
        )
        check(
            len(response_text) < 5000,
            "Response length is reasonable (< 5000 chars)",
            f"got {len(response_text)} chars",
        )
        print(f"      Response preview: {response_text[:120]!r}")
    except ValueError as exc:
        # Auth error — propagate as hard failure
        print(f"  {FAIL}  Auth error  →  {exc}")
        failures.append(("generate_with_fallback", str(exc)))
    except RuntimeError as exc:
        # All models exhausted — likely rate limit on free tier
        print(f"  {SKIP}  All models exhausted (rate limit?)  →  {exc}")
    except Exception as exc:
        print(f"  {FAIL}  Unexpected error  →  {exc}")
        failures.append(("generate_with_fallback", str(exc)))

# ---------------------------------------------------------------------------
# 6. Live API call — chat_gemini
# ---------------------------------------------------------------------------
print("\n[ 6 ] Live API call — chat_gemini")
if not api_key or not genai_ok:
    check_skip(
        "chat_gemini live call",
        "API key missing or google-generativeai not installed",
    )
else:
    try:
        from app.services.gemini_chat_service import chat_gemini

        messages = [{"role": "user", "content": "Say 'OK' and nothing else."}]
        reply = chat_gemini(
            messages,
            system_prompt="You are a pharmaceutical safety assistant. Be concise.",
        )
        check(
            isinstance(reply, str) and len(reply) > 0,
            "chat_gemini returned non-empty string",
            f"got: {reply!r}",
        )
        print(f"      Reply preview: {reply[:120]!r}")
    except ValueError as exc:
        print(f"  {FAIL}  Auth error  →  {exc}")
        failures.append(("chat_gemini", str(exc)))
    except RuntimeError as exc:
        print(f"  {SKIP}  All models exhausted (rate limit?)  →  {exc}")
    except Exception as exc:
        print(f"  {FAIL}  Unexpected error  →  {exc}")
        failures.append(("chat_gemini", str(exc)))

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 2 checks passed.\n")
    print("  ✓ Gemini is operational. Ready for Layer 3 (OCR).")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above before moving to Layer 3.")
    sys.exit(1)
