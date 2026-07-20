"""
SQLAlchemy ORM models for RepoMentor AI.

Tables:
- Repository:      one row per uploaded & ingested codebase
- IngestedFile:     one row per file that was parsed and chunked
- ChatSession:      one conversation thread scoped to a Repository
- ChatMessage:      one row per user/assistant message in a session
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship

from app.db.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    original_filename = Column(String, nullable=True)
    status = Column(String, default="processing")  # processing | ready | failed
    error_message = Column(Text, nullable=True)
    file_count = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)
    collection_name = Column(String, nullable=False)  # ChromaDB collection name
    created_at = Column(DateTime, default=datetime.utcnow)

    files = relationship("IngestedFile", back_populates="repository", cascade="all, delete-orphan")
    sessions = relationship("ChatSession", back_populates="repository", cascade="all, delete-orphan")


class IngestedFile(Base):
    __tablename__ = "ingested_files"

    id = Column(String, primary_key=True, default=_uuid)
    repository_id = Column(String, ForeignKey("repositories.id"), nullable=False)
    relative_path = Column(String, nullable=False)
    extension = Column(String, nullable=True)
    size_bytes = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)

    repository = relationship("Repository", back_populates="files")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, default=_uuid)
    repository_id = Column(String, ForeignKey("repositories.id"), nullable=False)
    title = Column(String, default="New Chat")
    created_at = Column(DateTime, default=datetime.utcnow)

    repository = relationship("Repository", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True, default=_uuid)
    session_id = Column(String, ForeignKey("chat_sessions.id"), nullable=False)
    role = Column(String, nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)
    sources = Column(Text, nullable=True)  # JSON-encoded list of source filenames
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("ChatSession", back_populates="messages")
