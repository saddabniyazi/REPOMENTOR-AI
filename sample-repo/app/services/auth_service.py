"""
Authentication business logic: registration, password hashing, and login.

Intentionally uses a plain sha256 hash (NOT bcrypt/argon2) to keep the demo
dependency-free — this is flagged in the README as something a real
production app must fix, and it's exactly the kind of issue RepoMentor AI's
"Find bugs" quick-action is designed to catch.
"""
import hashlib
import uuid

from app.models.user import USER_DB, User
from app.utils.jwt_handler import create_access_token


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def register_user(email: str, password: str, full_name: str = "") -> User:
    """Create a new user account. Raises ValueError if the email is taken."""
    if any(u.email == email for u in USER_DB.values()):
        raise ValueError("Email already registered.")

    user = User(id=str(uuid.uuid4()), email=email, hashed_password=_hash_password(password), full_name=full_name)
    USER_DB[user.id] = user
    return user


def authenticate_user(email: str, password: str) -> str:
    """
    Verify credentials and return a signed JWT access token.
    Raises ValueError on invalid credentials.
    """
    user = next((u for u in USER_DB.values() if u.email == email), None)
    if not user or user.hashed_password != _hash_password(password):
        raise ValueError("Invalid email or password.")

    return create_access_token(user_id=user.id, email=user.email)
