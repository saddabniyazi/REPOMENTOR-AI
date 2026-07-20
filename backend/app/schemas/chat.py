"""Pydantic request/response schemas for chat endpoints."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    repository_id: str
    title: Optional[str] = "New Chat"


class ChatSessionOut(BaseModel):
    id: str
    repository_id: str
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageOut(BaseModel):
    id: str
    role: str
    content: str
    sources: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatQueryRequest(BaseModel):
    session_id: str
    question: str = Field(..., min_length=1, max_length=4000)


class QuickAction(BaseModel):
    """Represents one of the pre-built prompt buttons shown in the UI."""
    id: str
    label: str
    prompt: str
