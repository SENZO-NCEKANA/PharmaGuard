"""
Multi-turn Gemini chat for the PharmaGuard assistant.
"""
import logging
from typing import Dict, List

from app.core.config import settings
from app.services.gemini_utils import (
    DEFAULT_GEMINI_MODEL,
    extract_response_text,
    format_model_errors,
    is_auth_gemini_error,
    is_retriable_gemini_error,
    models_to_try,
)

logger = logging.getLogger(__name__)


def _to_gemini_history(messages: List[Dict[str, str]]) -> tuple[List[dict], str]:
    """Convert OpenAI-style messages to Gemini history + latest user text."""
    turns: List[tuple[str, str]] = []
    for msg in messages:
        role = msg.get("role", "user")
        content = (msg.get("content") or "").strip()
        if not content:
            continue
        gemini_role = "user" if role == "user" else "model"
        turns.append((gemini_role, content))

    if not turns:
        return [], "Hello"

    while turns and turns[0][0] == "model":
        turns.pop(0)

    if not turns:
        return [], "Hello"

    last_role, last_content = turns[-1]
    prior = turns[:-1]

    history: List[dict] = []
    expected = "user"
    for role, content in prior:
        if role != expected:
            if role == "user" and expected == "model" and history and history[-1]["role"] == "user":
                history[-1]["parts"][0] += f"\n{content}"
            elif role == "model" and expected == "user":
                continue
            else:
                continue
        history.append({"role": role, "parts": [content]})
        expected = "model" if expected == "user" else "user"

    if last_role == "user":
        return history, last_content

    if last_role == "model":
        if expected == "model":
            history.append({"role": "model", "parts": [last_content]})
        return history, "Please continue."

    return history, last_content or "Hello"


def chat_gemini(messages: List[Dict[str, str]], system_prompt: str) -> str:
    """Run multi-turn chat via Gemini. Returns assistant reply text."""
    api_key = (settings.GEMINI_API_KEY or "").strip()
    preferred = (settings.GEMINI_MODEL or DEFAULT_GEMINI_MODEL).strip()

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set")

    try:
        import google.generativeai as genai
    except ImportError as e:
        raise ImportError("Install google-generativeai") from e

    genai.configure(api_key=api_key)
    history, user_message = _to_gemini_history(messages)

    model_errors: Dict[str, Exception] = {}
    for model_name in models_to_try(preferred):
        try:
            model = genai.GenerativeModel(
                model_name,
                system_instruction=system_prompt,
            )
            chat_session = model.start_chat(history=history)
            response = chat_session.send_message(user_message)
            text = extract_response_text(response)
            if not text:
                raise RuntimeError("Gemini returned an empty response")
            logger.info("Gemini chat reply from model: %s", model_name)
            return text
        except Exception as e:
            if is_auth_gemini_error(e):
                logger.error("Gemini authentication failed: %s", e)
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

    tried = ", ".join(models_to_try(preferred))
    detail = format_model_errors(model_errors) if model_errors else "unknown"
    raise RuntimeError(
        f"No working Gemini model for chat. Tried: {tried}. Errors: {detail}"
    )
