"""
TaskFlow API - a small task management REST API.

This is a sample repository shipped with RepoMentor AI so you can try the
assistant immediately without needing your own codebase. Upload
`sample-repo.zip` and try asking:
    - "Explain this project"
    - "How does login work?"
    - "Where is JWT implemented?"
    - "Which APIs are available?"
    - "Find bugs"
"""
from fastapi import FastAPI

from app.routes import auth, tasks, users

app = FastAPI(title="TaskFlow API", version="0.1.0")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)


@app.get("/health")
def health():
    """Simple liveness check used by uptime monitors."""
    return {"status": "ok"}
