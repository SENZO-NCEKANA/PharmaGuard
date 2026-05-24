"""
PharmaGuard agentic workflow engine.

Builds a LangChain AgentExecutor backed by Gemini function calling.
The agent autonomously calls OCR, regulation retrieval, label compliance,
similarity search, and product analysis tools to produce a risk report.

Public API:
    from app.agents.pharma_agent import run_pharma_agent
    result = run_pharma_agent(query="Analyze Panado 500mg")
    # result = {"answer": str, "steps": list, "iterations": int}
"""

import logging
import threading
from typing import Any

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.tools import ALL_TOOLS
from app.core.config import settings

logger = logging.getLogger(__name__)

# Cached singleton — built once, reused across requests
_executor: AgentExecutor | None = None
_executor_lock = threading.Lock()

_SYSTEM_PROMPT = """\
You are PharmaGuard, a pharmaceutical regulatory compliance AI assistant
for South Africa.

Your role is to analyse medicines, packaging, and product labels for
regulatory compliance and safety risks. You have access to specialised
tools for OCR, regulatory guidelines, label compliance checking,
LASA (Look-Alike Sound-Alike) detection, and AI analysis.

When asked to analyse packaging or assess regulatory risk:
1. If an image is provided (base64), call ocr_extract_text first.
2. Call retrieve_regulations with the product name or active ingredient.
3. Call check_label_compliance on the extracted or provided text.
4. Call search_similar_products to detect LASA confusion risks.
5. Call analyze_product_text for a comprehensive risk assessment.
6. Summarise findings with a clear RISK LEVEL: LOW, MEDIUM, or HIGH.

Report format:
## Regulatory Risk Report
**Product**: <name>
**Risk Level**: LOW / MEDIUM / HIGH
**Key Findings**: <bullet list>
**Compliance Issues**: <missing or non-compliant label elements>
**LASA Risks**: <similar products found>
**Recommendations**: <action items>

Rules:
- Never name specific regulatory authorities; use "the medicines
  regulatory authority" instead.
- Always cite which regulations were retrieved in your findings.
- If a tool fails, note it and continue with available information.
"""


def _build_executor() -> AgentExecutor:
    api_key = (settings.GEMINI_API_KEY or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=api_key,
        temperature=0.1,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", _SYSTEM_PROMPT),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )
    agent = create_tool_calling_agent(llm, ALL_TOOLS, prompt)
    return AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        verbose=False,
        max_iterations=6,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )


def _get_executor() -> AgentExecutor:
    """Return cached executor, building it once on first call."""
    global _executor
    if _executor is not None:
        return _executor
    with _executor_lock:
        if _executor is None:
            _executor = _build_executor()
    return _executor


def _format_steps(intermediate_steps: list[Any]) -> list[dict[str, Any]]:
    steps = []
    for action, observation in intermediate_steps:
        steps.append(
            {
                "tool": getattr(action, "tool", str(action)),
                "input": getattr(action, "tool_input", {}),
                "output": str(observation)[:2000],
            }
        )
    return steps


def run_pharma_agent(
    query: str,
    image_base64: str | None = None,
    image_content_type: str = "image/jpeg",
) -> dict[str, Any]:
    """
    Run the PharmaGuard agent on a query (+ optional image) and return
    a structured result including tool call steps and the final answer.
    """
    full_input = query
    if image_base64:
        full_input = (
            f"{query}\n\n"
            f"An image has been provided for OCR analysis.\n"
            f"content_type: {image_content_type}\n"
            f"image_base64: {image_base64}"
        )

    try:
        executor = _get_executor()
        raw = executor.invoke({"input": full_input})
        steps = _format_steps(raw.get("intermediate_steps") or [])
        return {
            "answer": raw.get("output", ""),
            "steps": steps,
            "iterations": len(steps),
        }
    except ValueError as exc:
        logger.warning("PharmaAgent config error: %s", exc)
        return {
            "answer": str(exc),
            "steps": [],
            "iterations": 0,
            "error": str(exc),
        }
    except Exception:
        logger.exception("PharmaAgent execution failed")
        raise
