"""
PharmaGuard AI chat assistant service (Gemini-only).
"""
import logging
from typing import Any, Dict, List, Literal

from app.core.config import settings
from app.services.mock_agent_service import chat_mock

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the PharmaGuard AI assistant — a helpful advisor for a pharmaceutical \
similarity detection platform used by regulatory affairs, quality assurance, and pharmacy professionals.

Your role:
- Explain what PharmaGuard does and how to use its tools (Name Analysis, Packaging Analysis, \
Risk Assessment, Surveillance)
- Explain South African regulatory look-alike name and packaging review concepts at a high level
- Explain label compliance: required elements (active ingredient, dosage, warnings, storage, \
manufacturer, batch/expiry) and paracetamol safety warnings when relevant
- Point users to the right feature page when they want to run an analysis

Important constraints:
- You provide decision-support information only — NOT medical advice, legal advice, or regulatory approval
- Never claim results guarantee regulatory approval or patient outcomes
- Encourage human review by qualified professionals
- Do not invent specific regulatory rulings or product approvals

Keep answers clear, concise, and practical. Use markdown sparingly (bold, bullet lists) when helpful.
"""

AgentMode = Literal["openai", "gemini", "demo"]

DEMO_PREFIX = (
    "Live AI is temporarily unavailable (Gemini API issue). "
    "Showing a guided demo response:\n\n"
)


def _has_gemini() -> bool:
    return bool(settings.GEMINI_API_KEY) and not settings.DEMO_MODE


def get_agent_mode() -> AgentMode:
    if _has_gemini():
        return "gemini"
    return "demo"


def get_agent_status() -> Dict[str, Any]:
    mode = get_agent_mode()
    model = settings.GEMINI_MODEL if mode == "gemini" else None
    return {
        "available": True,
        "mode": mode,
        "model": model,
    }


def _get_rag_enriched_prompt(user_message: str) -> str:
    """Prepend retrieved knowledge chunks to the system prompt when available."""
    try:
        from app.core.config import settings
        from app.rag.retriever import get_rag_context

        if not settings.RAG_ENABLED:
            return SYSTEM_PROMPT

        context = get_rag_context(user_message)
        if not context:
            return SYSTEM_PROMPT

        return (
            SYSTEM_PROMPT
            + "\n\n--- RETRIEVED PHARMACEUTICAL KNOWLEDGE ---\n"
            + context
            + "\n---"
        )
    except Exception as exc:
        logger.warning("RAG enrichment failed: %s", exc)
        return SYSTEM_PROMPT


def _chat_gemini(messages: List[Dict[str, str]]) -> str:
    from app.services.gemini_chat_service import chat_gemini

    user_message = next(
        (m.get("content", "") for m in reversed(messages) if m.get("role") == "user"),
        "",
    )
    enriched_prompt = _get_rag_enriched_prompt(user_message)
    return chat_gemini(messages, enriched_prompt)


def _chat_demo(messages: List[Dict[str, str]], prefix_note: bool = False) -> Dict[str, Any]:
    result = chat_mock(messages)
    if prefix_note:
        result["reply"] = DEMO_PREFIX + result["reply"]
    return result


def chat(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Run agent chat. messages: list of {role, content} with role in user|assistant.
    Returns {reply, mode}.
    """
    if not messages:
        return _chat_demo([{"role": "user", "content": ""}])

    if settings.DEMO_MODE:
        return _chat_demo(messages)

    if _has_gemini():
        try:
            reply = _chat_gemini(messages)
            return {"reply": reply, "mode": "gemini"}
        except Exception as e:
            logger.error("Agent Gemini error: %s", e)
            return _chat_demo(messages, prefix_note=True)

    return _chat_demo(messages)
