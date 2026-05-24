"""
AI chat assistant endpoints.
"""
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.schemas.agent import (
    AgentChatRequest,
    AgentChatResponse,
    AgentStatusResponse,
)
from app.services.agent_service import chat, get_agent_status

router = APIRouter()


class AgentWorkflowRequest(BaseModel):
    query: str
    image_base64: Optional[str] = None
    image_content_type: str = "image/jpeg"


@router.get(
    "/status",
    response_model=AgentStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Agent availability",
    description=(
        "Returns whether the assistant uses Gemini or demo mode "
        "(no secrets exposed)"
    ),
)
def agent_status() -> AgentStatusResponse:
    """Return agent availability and mode."""
    data = get_agent_status()
    return AgentStatusResponse(**data)


@router.post(
    "/chat",
    response_model=AgentChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Chat with PharmaGuard assistant",
    description="Send conversation history and receive an assistant reply",
)
def agent_chat(request: AgentChatRequest) -> AgentChatResponse:
    """Run agent chat and return assistant reply."""
    payload = [
        {"role": m.role, "content": m.content} for m in request.messages
    ]
    result = chat(payload)
    return AgentChatResponse(**result)


@router.post(
    "/rebuild-index",
    status_code=status.HTTP_200_OK,
    summary="Rebuild RAG knowledge index",
    description=(
        "Re-embeds all pharmaceutical knowledge chunks via Gemini. "
        "Call after updating the knowledge base."
    ),
)
def rebuild_index() -> Dict[str, Any]:
    """Force a full rebuild of the RAG embedding index."""
    from app.rag.retriever import rebuild_knowledge_index

    try:
        stats = rebuild_knowledge_index()
        return {"success": True, **stats}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


@router.post(
    "/multi-workflow",
    status_code=status.HTTP_200_OK,
    summary="Run coordinated multi-agent pharmaceutical analysis",
    description=(
        "Four specialist agents collaborate: OCR extracts image text, "
        "Compliance checks regulatory requirements, "
        "Similarity detects LASA risks, "
        "and Reporting synthesizes a final risk report. "
        "Response includes per-agent results and orchestration steps."
    ),
)
def multi_agent_workflow(request: AgentWorkflowRequest) -> Dict[str, Any]:
    """
    Orchestrate OCR, Compliance, Similarity, and Reporting specialist agents
    to produce a comprehensive pharmaceutical regulatory risk report.
    """
    from app.agents.orchestrator import run_multi_agent_workflow

    try:
        return run_multi_agent_workflow(
            query=request.query,
            image_base64=request.image_base64,
            image_content_type=request.image_content_type,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@router.post(
    "/workflow",
    status_code=status.HTTP_200_OK,
    summary="Run agentic pharmaceutical analysis workflow",
    description=(
        "The AI autonomously calls OCR, regulation retrieval, label compliance "
        "checking, and LASA similarity search tools to produce a regulatory risk "
        "report. Returns tool call steps alongside the final answer."
    ),
)
def agent_workflow(request: AgentWorkflowRequest) -> Dict[str, Any]:
    """
    Orchestrate a multi-step pharmaceutical compliance analysis using LangChain
    tool calling on Gemini. Optionally accepts a base64-encoded packaging image
    for OCR-first workflows.
    """
    from app.agents.pharma_agent import run_pharma_agent

    try:
        return run_pharma_agent(
            query=request.query,
            image_base64=request.image_base64,
            image_content_type=request.image_content_type,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
