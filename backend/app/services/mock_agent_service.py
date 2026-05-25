"""
Mock agent responses for DEMO_MODE or when Gemini is not configured.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def _last_user_message(messages: list[dict[str, str]]) -> str:
    for msg in reversed(messages):
        if msg.get("role") == "user":
            return (msg.get("content") or "").strip().lower()
    return ""


def chat_mock(messages: list[dict[str, str]]) -> dict[str, Any]:
    """Return a helpful demo reply based on keywords in the latest user message."""
    logger.info("[DEMO MODE] Agent chat with %d messages", len(messages))
    text = _last_user_message(messages)

    if not text:
        return {
            "reply": (
                "Hello! I'm the PharmaGuard assistant (demo mode). "
                "Ask me about name analysis, packaging comparison, risk assessment, "
                "label compliance, or how to use the platform."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("packaging", "ocr", "image", "label", "box")):
        return {
            "reply": (
                "**Packaging Analysis** compares two packaging images or descriptions.\n\n"
                "- Go to **Features → Packaging Analysis** (`/features/packaging`)\n"
                "- Upload two images (sample files are in `public/samples/packaging/`)\n"
                "- You'll get OCR text, similarity comparison, and a **label compliance checklist** "
                "(required labeling + paracetamol safety warnings when applicable)\n\n"
                "This is decision-support only — always have qualified professionals review results."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("name", "similar", "phonetic", "brand")):
        return {
            "reply": (
                "**Name Analysis** checks if a proposed product name is too similar to existing medicines.\n\n"
                "- Open **Features → Name Analysis** (`/features/name`)\n"
                "- Enter the proposed name and compare against your product list\n\n"
                "Use this early in brand development to reduce look-alike confusion risk."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("risk", "classif", "regulatory")):
        return {
            "reply": (
                "**Risk Assessment** classifies a product and returns a regulatory risk category.\n\n"
                "- Open **Features → Risk Assessment** (`/features/risk`)\n"
                "- Provide product name and description\n\n"
                "Outputs support compliance workflows; they are not approvals or medical advice."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("surveillance", "monitor", "catalog")):
        return {
            "reply": (
                "**Surveillance** monitors one product against your full catalog for naming conflicts.\n\n"
                "- Open **Features → Surveillance** (`/features/surveillance`)\n\n"
                "Useful for post-market monitoring of look-alike risks."
            ),
            "mode": "demo",
        }

    if any(
        k in text
        for k in ("compliance", "paracetamol", "warning", "ingredient", "dosage", "storage")
    ):
        return {
            "reply": (
                "PharmaGuard checks packaging labels for **required labeling**:\n"
                "- Active ingredient declaration\n"
                "- Dosage instructions\n"
                "- Warning statements\n"
                "- Storage instructions\n"
                "- Manufacturer information\n"
                "- Batch and expiry details\n\n"
                "For **paracetamol** products, it also checks safety warnings (liver damage, overdose, "
                "allergic reactions, interactions). Run **Packaging Analysis** with two images to see the checklist.\n\n"
                "See also **FAQ** (`/faq`) and **Privacy** (`/privacy`)."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("gemini", "api key", "demo mode", "live", "enable")):
        return {
            "reply": (
                "To use **live Gemini** responses (instead of demo mode):\n\n"
                "1. Get a free key at https://aistudio.google.com/app/apikey\n"
                "2. Set `GEMINI_API_KEY=your-key` in `backend/.env`\n"
                "3. Set `DEMO_MODE=false`\n"
                "4. Restart the backend server\n\n"
                "The API key stays on the server only — never put it in the frontend."
            ),
            "mode": "demo",
        }

    if any(k in text for k in ("regulator", "who", "what is", "what does")):
        return {
            "reply": (
                "**PharmaGuard** is an AI-assisted platform for detecting similar pharmaceutical "
                "names and packaging — supporting South African regulatory look-alike review workflows.\n\n"
                "It's for regulatory affairs, QA, and pharmacy teams. It does **not** replace "
                "professional judgment, regulatory authorities, or medical/legal advice.\n\n"
                "Explore **Features** (`/features`) or ask about name, packaging, risk, or surveillance tools."
            ),
            "mode": "demo",
        }

    return {
        "reply": (
            "I'm running in **demo mode** (no Gemini API key or `DEMO_MODE=true`).\n\n"
            "I can help you understand:\n"
            "- **Name Analysis** — look-alike brand names\n"
            "- **Packaging Analysis** — OCR + compliance checklist\n"
            "- **Risk Assessment** — regulatory classification\n"
            "- **Surveillance** — catalog monitoring\n\n"
            "Try asking about one of these, or visit `/features`. "
            "For live AI, configure `GEMINI_API_KEY` and set `DEMO_MODE=false` in the backend."
        ),
        "mode": "demo",
    }
