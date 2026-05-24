"""
Shared Gemini helpers for chat, analysis, and standalone clients.
"""
import json
import logging
import re
from typing import Any, Dict, List, Optional, Sequence

logger = logging.getLogger(__name__)

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
FALLBACK_MODELS: Sequence[str] = (
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-pro",
)


def models_to_try(preferred: str) -> List[str]:
    seen: set[str] = set()
    ordered: List[str] = []
    for name in (preferred, *FALLBACK_MODELS):
        name = name.strip()
        if name and name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def extract_response_text(response) -> str:
    """Extract text from a Gemini response, including blocked/safety cases."""
    if response is None:
        return ""

    text = getattr(response, "text", None)
    if text:
        return text.strip()

    candidates = getattr(response, "candidates", None) or []
    parts: list[str] = []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        if not content:
            continue
        for part in getattr(content, "parts", None) or []:
            part_text = getattr(part, "text", None)
            if part_text:
                parts.append(part_text)
    return "\n".join(parts).strip()


def safe_int(value: Any, default: int = 0) -> int:
    """Coerce model JSON values to int (handles 'high', floats, strings)."""
    if value is None:
        return default
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        stripped = value.strip().lower()
        if stripped.isdigit():
            return int(stripped)
        level_map = {"low": 30, "medium": 50, "high": 75, "critical": 90}
        if stripped in level_map:
            return level_map[stripped]
    return default


def safe_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def parse_json_block(text: str) -> Optional[Dict[str, Any]]:
    """Extract a JSON object from model text output."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            return None
    return None


def is_auth_gemini_error(exc: Exception) -> bool:
    try:
        from google.api_core import exceptions as google_exceptions
    except ImportError:
        return False

    if isinstance(
        exc,
        (google_exceptions.PermissionDenied, google_exceptions.Unauthenticated),
    ):
        return True

    err = str(exc).lower()
    return "api key" in err or "permission" in err or "unauthenticated" in err


def is_retriable_gemini_error(exc: Exception) -> bool:
    try:
        from google.api_core import exceptions as google_exceptions
    except ImportError:
        return False

    if isinstance(
        exc,
        (
            google_exceptions.NotFound,
            google_exceptions.ResourceExhausted,
            google_exceptions.InvalidArgument,
        ),
    ):
        return True

    err = str(exc).lower()
    return any(
        phrase in err
        for phrase in (
            "not found",
            "404",
            "quota",
            "rate limit",
            "resource exhausted",
            "history must start",
            "must alternate",
            "invalid argument",
        )
    )


def _short_error(exc: Exception) -> str:
    msg = str(exc).strip().replace("\n", " ")
    if len(msg) > 120:
        msg = msg[:117] + "..."
    return f"{type(exc).__name__}: {msg}"


def format_model_errors(errors: Dict[str, Exception]) -> str:
    return "; ".join(f"{model}: {_short_error(err)}" for model, err in errors.items())


def generate_with_fallback(
    prompt: str,
    *,
    api_key: str,
    preferred_model: str,
    system_instruction: Optional[str] = None,
) -> str:
    """
    Run generate_content with model fallback chain.
    Raises ValueError on auth failure; RuntimeError with per-model summary if all fail.
    """
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model_errors: Dict[str, Exception] = {}

    for model_name in models_to_try(preferred_model):
        try:
            kwargs: Dict[str, Any] = {}
            if system_instruction:
                kwargs["system_instruction"] = system_instruction
            model = genai.GenerativeModel(model_name, **kwargs)
            response = model.generate_content(prompt)
            text = extract_response_text(response)
            if not text:
                raise RuntimeError("Gemini returned an empty response")
            logger.info("Gemini response from model: %s", model_name)
            return text
        except Exception as e:
            if is_auth_gemini_error(e):
                raise ValueError(
                    "GEMINI_API_KEY is invalid or not authorized. Check backend/.env."
                ) from e
            if is_retriable_gemini_error(e):
                logger.warning(
                    "Gemini model unavailable (%s), trying next: %s",
                    type(e).__name__,
                    model_name,
                )
                model_errors[model_name] = e
                continue
            raise

    tried = ", ".join(models_to_try(preferred_model))
    detail = format_model_errors(model_errors) if model_errors else "unknown"
    raise RuntimeError(
        f"No working Gemini model found. Tried: {tried}. Errors: {detail}"
    )
