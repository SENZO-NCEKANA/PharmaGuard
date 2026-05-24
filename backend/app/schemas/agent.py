"""
Schemas for the PharmaGuard AI chat assistant.
"""
from typing import List, Literal
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=8000)


class AgentChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., min_length=1, max_length=20)


class AgentChatResponse(BaseModel):
    reply: str
    mode: Literal["openai", "gemini", "demo"]


class AgentStatusResponse(BaseModel):
    available: bool
    mode: Literal["openai", "gemini", "demo"]
    model: str | None = None
