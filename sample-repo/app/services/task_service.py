"""Business logic for creating and listing tasks, scoped per owner."""
import uuid
from typing import List

from app.models.task import TASK_DB, Task


def create_task(owner_id: str, title: str, description: str = "") -> Task:
    task = Task(id=str(uuid.uuid4()), owner_id=owner_id, title=title, description=description)
    TASK_DB[task.id] = task
    return task


def list_tasks_for_user(owner_id: str) -> List[Task]:
    return [t for t in TASK_DB.values() if t.owner_id == owner_id]


def complete_task(task_id: str, owner_id: str) -> Task:
    task = TASK_DB.get(task_id)
    if not task or task.owner_id != owner_id:
        raise ValueError("Task not found.")
    task.is_complete = True
    return task
