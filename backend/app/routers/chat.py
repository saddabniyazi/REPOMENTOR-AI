"""
Chat endpoints.

`POST /api/chat/sessions`     - create a new chat session for a repository
`GET  /api/chat/sessions/{id}/messages` - fetch chat history
`POST /api/chat/query`        - ask a question, streamed back via SSE

Streaming uses Server-Sent Events (SSE) so the Next.js frontend can render
tokens as they arrive, matching the "Streaming AI responses" requirement.
"""
import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import ChatMessage, ChatSession, Repository
from app.schemas.chat import (
    ChatMessageOut,
    ChatQueryRequest,
    ChatSessionCreate,
    ChatSessionOut,
)
from app.services.rag_service import extract_unique_sources, retrieve_relevant_chunks, stream_answer

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionOut)
def create_session(payload: ChatSessionCreate, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == payload.repository_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    if repo.status != "ready":
        raise HTTPException(status_code=400, detail=f"Repository is not ready (status: {repo.status}).")

    session = ChatSession(repository_id=payload.repository_id, title=payload.title or "New Chat")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageOut])
def get_messages(session_id: str, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    out = []
    for m in messages:
        out.append(
            ChatMessageOut(
                id=m.id,
                role=m.role,
                content=m.content,
                sources=json.loads(m.sources) if m.sources else None,
                created_at=m.created_at,
            )
        )
    return out


@router.post("/query")
async def query_chat(payload: ChatQueryRequest, db: Session = Depends(get_db)):
    """
    Streams the assistant's answer as Server-Sent Events.

    Event payloads:
      {"type": "sources", "sources": [...]}   -> sent once, immediately
      {"type": "token", "content": "..."}      -> sent repeatedly while streaming
      {"type": "done"}                         -> sent once, at the end
      {"type": "error", "message": "..."}      -> sent on failure
    """
    session = db.query(ChatSession).filter(ChatSession.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    repo = db.query(Repository).filter(Repository.id == session.repository_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    # Persist the user's message immediately.
    user_message = ChatMessage(session_id=session.id, role="user", content=payload.question)
    db.add(user_message)
    db.commit()

    # Build short-term chat history for conversational context.
    prior_messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    # Normalize roles to LangChain's expected ("human" | "ai") tuple format.
    chat_history = [("human" if m.role == "user" else "ai", m.content) for m in prior_messages[:-1]]

    chunks = retrieve_relevant_chunks(repo.collection_name, payload.question)
    sources = extract_unique_sources(chunks)

    async def event_generator():
        full_answer = ""
        yield {"event": "message", "data": json.dumps({"type": "sources", "sources": sources})}
        try:
            async for token in stream_answer(repo.collection_name, payload.question, chat_history):
                full_answer += token
                yield {"event": "message", "data": json.dumps({"type": "token", "content": token})}
        except Exception as e:  # noqa: BLE001
            yield {"event": "message", "data": json.dumps({"type": "error", "message": str(e)})}
            return
        finally:
            if full_answer:
                assistant_message = ChatMessage(
                    session_id=session.id,
                    role="assistant",
                    content=full_answer,
                    sources=json.dumps(sources),
                )
                db.add(assistant_message)
                db.commit()

        yield {"event": "message", "data": json.dumps({"type": "done"})}

    return EventSourceResponse(event_generator())
