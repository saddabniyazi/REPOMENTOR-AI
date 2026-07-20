"""In-memory user model for the TaskFlow demo (no real database)."""
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class User:
    id: str
    email: str
    hashed_password: str
    full_name: str = ""


# NOTE: this is an in-memory store for demo purposes only. A real deployment
# would replace this with a proper database (see UserRepository pattern).
USER_DB: Dict[str, User] = {}
