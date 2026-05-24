"""
Layer 1 — FastAPI stability test.

Checks (in order):
  1. Server is reachable on port 8000
  2. GET /  returns 200 + expected JSON shape
  3. GET /health  returns 200 + database: connected
  4. GET /docs    returns 200 (OpenAPI UI is mounted)
  5. GET /api/v1/analysis/health  returns 200 (router registered)
  6. CORS header present on a preflight request

Run:
  cd backend
  python test_layer1_fastapi.py
"""

import sys
import json
import urllib.request
import urllib.error

BASE = "http://localhost:8000"
PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
failures = []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get(path: str, *, label: str, timeout: int = 5):
    """HTTP GET, return (status_code, body_dict). Prints result immediately."""
    url = BASE + path
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = json.loads(resp.read().decode())
            print(f"  {PASS}  {label}")
            return resp.status, body
    except urllib.error.HTTPError as exc:
        body = {}
        try:
            body = json.loads(exc.read().decode())
        except Exception:
            pass
        print(f"  {FAIL}  {label}  →  HTTP {exc.code}")
        failures.append((label, f"HTTP {exc.code}: {body}"))
        return exc.code, body
    except Exception as exc:
        print(f"  {FAIL}  {label}  →  {exc}")
        failures.append((label, str(exc)))
        return 0, {}


def check(condition: bool, label: str, detail: str = ""):
    """Assert a condition, print result."""
    if condition:
        print(f"  {PASS}  {label}")
    else:
        print(f"  {FAIL}  {label}  →  {detail}")
        failures.append((label, detail))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

print("\n══════════════════════════════════════")
print("  Layer 1 — FastAPI stability checks")
print("══════════════════════════════════════\n")

# 1. Server reachable
print("[ 1 ] Server reachable")
status, body = get("/", label="GET / → 200")
check(status == 200, "Root returns 200", f"got {status}")
check("status" in body, "Root body has 'status' key", str(body))
check(body.get("status") == "operational", "status == 'operational'", str(body))

# 2. Health endpoint
print("\n[ 2 ] Health endpoint")
status, body = get("/health", label="GET /health → 200")
check(status == 200, "Health returns 200", f"got {status}")
check("database" in body, "Health body has 'database' key", str(body))
db_val = body.get("database", "")
check(
    db_val == "connected",
    "Database is connected",
    f"database = {db_val!r}  ← check PostgreSQL is running and DATABASE_URL is correct",
)
check("environment" in body, "Health body has 'environment' key", str(body))

# 3. OpenAPI docs mounted
print("\n[ 3 ] OpenAPI docs")
try:
    with urllib.request.urlopen(BASE + "/docs", timeout=5) as r:
        status = r.status
    print(f"  {PASS}  GET /docs → {status}")
    check(status == 200, "Docs page returns 200", f"got {status}")
except Exception as exc:
    print(f"  {FAIL}  GET /docs  →  {exc}")
    failures.append(("GET /docs", str(exc)))

# 4. API v1 router registered
print("\n[ 4 ] API v1 router")
status, body = get("/api/v1/analysis/health", label="GET /api/v1/analysis/health → 200")
check(status == 200, "Analysis health returns 200", f"got {status}")
check(body.get("status") == "healthy", "Analysis status == 'healthy'", str(body))

# 5. CORS preflight
print("\n[ 5 ] CORS header")
try:
    req = urllib.request.Request(
        BASE + "/health",
        headers={"Origin": "http://localhost:3000"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        cors = r.headers.get("Access-Control-Allow-Origin", "")
    has_cors = bool(cors)
    check(has_cors, "CORS Allow-Origin header present", f"got: {cors!r}")
except Exception as exc:
    print(f"  {FAIL}  CORS check  →  {exc}")
    failures.append(("CORS check", str(exc)))

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 1 checks passed.\n")
    print("  ✓ FastAPI is stable. Ready for Layer 2 (Gemini).")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above before moving to Layer 2.")
    sys.exit(1)
