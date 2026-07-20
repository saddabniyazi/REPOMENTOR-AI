"""
RepoMentor AI - FastAPI application entrypoint.

Run with:
    uvicorn app.main:app --reload --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.database import init_db
from app.routers import chat, repos, upload

settings = get_settings()

app = FastAPI(
    title="RepoMentor AI",
    description="AI-powered GitHub Repository & Codebase Assistant using RAG.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """Create SQLite tables and required storage directories on boot."""
    import os
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.chroma_persist_dir, exist_ok=True)
    init_db()


app.include_router(upload.router)
app.include_router(repos.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"service": "RepoMentor AI", "status": "running"}


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
