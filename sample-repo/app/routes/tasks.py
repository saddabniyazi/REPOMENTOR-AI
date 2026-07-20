"""Task management endpoints (protected by JWT)."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.services.task_service import complete_task, create_task, list_tasks_for_user
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class CreateTaskRequest(BaseModel):
    title: str
    description: str = ""


@router.post("")
def create_new_task(payload: CreateTaskRequest, current_user: dict = Depends(get_current_user)):
    """Create a task owned by the current user."""
    task = create_task(current_user["sub"], payload.title, payload.description)
    return task


@router.get("")
def list_my_tasks(current_user: dict = Depends(get_current_user)):
    """List all tasks belonging to the current user."""
    return list_tasks_for_user(current_user["sub"])


@router.post("/{task_id}/complete")
def mark_task_complete(task_id: str, current_user: dict = Depends(get_current_user)):
    """
    Mark a task as complete.

    NOTE: intentionally left without a try/except around ValueError below —
    a good example for the "Find bugs" quick-action, which should flag that
    this will surface as an unhandled 500 instead of a clean 404 when the
    task doesn't exist or belongs to another user.
    """
    task = complete_task(task_id, current_user["sub"])
    return task
