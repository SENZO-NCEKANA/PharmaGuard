import sys
from pathlib import Path

# Ensure backend/ is on sys.path so `services` resolves when run from any cwd
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

from services.gemini_client import ask_gemini


def pharma_agent(medicine_data: dict):
    prompt = f"""
You are a pharmaceutical compliance AI assistant.

Analyze this medicine data:

{medicine_data}

Return:
- Risk Level (Low / Moderate / High)
- Reasons
- Missing compliance fields
- Recommendation
- Confidence score (0-100)

Be precise and regulatory-focused.
"""

    return ask_gemini(prompt)
