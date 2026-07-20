"""Endpoints for listing and inspecting ingested repositories."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import IngestedFile, Repository
from app.schemas.chat import QuickAction
from app.schemas.repo import RepositoryFileOut, RepositoryListItem, RepositoryOut
from app.services.vector_store_service import delete_collection

router = APIRouter(prefix="/api/repos", tags=["repositories"])

# Pre-built prompts surfaced as quick-action buttons in the chat UI.
QUICK_ACTIONS: List[QuickAction] = [
    QuickAction(id="explain-project", label="Explain this project", prompt="Explain this project: what does it do, how is it structured, and what are the key modules?"),
    QuickAction(id="auth-flow", label="How authentication works?", prompt="How does authentication work in this codebase? Walk through the flow end to end."),
    QuickAction(id="jwt", label="Where is JWT implemented?", prompt="Where is JWT (JSON Web Token) implemented in this codebase? Show the relevant files and logic."),
    QuickAction(id="apis", label="Which APIs are available?", prompt="List all the API endpoints available in this project, with their HTTP method and purpose."),
    QuickAction(id="login-flow", label="How does login work?", prompt="Explain the login flow in this codebase step by step."),
    QuickAction(id="find-bugs", label="Find bugs", prompt="Review the codebase and identify potential bugs, edge cases, or risky patterns, citing exact files."),
    QuickAction(id="improvements", label="Suggest improvements", prompt="Suggest concrete improvements to code quality, architecture, or performance in this codebase."),
    QuickAction(id="readme", label="Generate README", prompt="Generate a complete, well-structured README.md for this project based on its actual code."),
    QuickAction(id="api-docs", label="Generate API documentation", prompt="Generate API documentation (endpoints, methods, request/response shapes) based on the actual code."),
]


@router.get("/quick-actions", response_model=List[QuickAction])
def get_quick_actions():
    """Returns the fixed list of suggested prompts shown as buttons in the UI."""
    return QUICK_ACTIONS


@router.get("", response_model=List[RepositoryListItem])
def list_repositories(db: Session = Depends(get_db)):
    """List all previously ingested repositories, most recent first."""
    return db.query(Repository).order_by(Repository.created_at.desc()).all()


@router.get("/{repo_id}", response_model=RepositoryOut)
def get_repository(repo_id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    return repo


@router.get("/{repo_id}/files", response_model=List[RepositoryFileOut])
def get_repository_files(repo_id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    files = (
        db.query(IngestedFile)
        .filter(IngestedFile.repository_id == repo_id)
        .order_by(IngestedFile.relative_path)
        .all()
    )
    return files


@router.delete("/{repo_id}")
def delete_repository(repo_id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    delete_collection(repo.collection_name)
    db.delete(repo)
    db.commit()
    return {"detail": "Repository deleted."}
