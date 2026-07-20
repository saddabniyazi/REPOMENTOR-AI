"""In-memory task model for the TaskFlow demo."""
from dataclasses import dataclass
from typing import Dict


@dataclass
class Task:
    id: str
    owner_id: str
    title: str
    description: str = ""
    is_complete: bool = False


TASK_DB: Dict[str, Task] = {}
