"""
Shared helper for building LangChain AgentExecutors.

All specialist agents and the orchestrator call build_agent_executor()
instead of duplicating the LLM + prompt + agent construction boilerplate.
"""

import json
import logging
from typing import Any

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings

logger = logging.getLogger(__name__)


def build_agent_executor(
    system_prompt: str,
    tools: list,
    max_iterations: int = 8,
) -> AgentExecutor:
    """Build a Gemini-backed LangChain AgentExecutor for a specialized agent."""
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
            ("system", system_prompt),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        max_iterations=max_iterations,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )


def format_steps(intermediate_steps: list[Any]) -> list[dict[str, Any]]:
    """Convert LangChain intermediate_steps into a clean serialisable list."""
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


def parse_json_output(raw_output: str) -> Any:
    """
    Try to extract a JSON object from agent output.
    Falls back to returning the raw string in a wrapper dict.
    """
    text = raw_output.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(line for line in lines if not line.startswith("```")).strip()
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return {"raw": raw_output}
