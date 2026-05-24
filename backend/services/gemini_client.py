"""
Google Gemini client for standalone agent scripts.
Loads GEMINI_API_KEY from backend/.env.
"""
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

_BACKEND_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_BACKEND_ROOT / ".env")

if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))


def ask_gemini(prompt: str) -> str:
    """Send a prompt to Gemini and return the text response."""
    from app.services.gemini_utils import DEFAULT_GEMINI_MODEL, generate_with_fallback

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    preferred = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to backend/.env (see .env.example)."
        )

    return generate_with_fallback(
        prompt,
        api_key=api_key,
        preferred_model=preferred,
    )
