"""Pydantic request/response schemas for repository upload & status endpoints."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class RepositoryOut(BaseModel):
    id: str
    name: str
    status: str
    error_message: Optional[str] = None
    file_count: int
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class RepositoryFileOut(BaseModel):
    relative_path: str
    extension: Optional[str]
    size_bytes: int
    chunk_count: int

    class Config:
        from_attributes = True


class RepositoryListItem(BaseModel):
    id: str
    name: str
    status: str
    file_count: int
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True
