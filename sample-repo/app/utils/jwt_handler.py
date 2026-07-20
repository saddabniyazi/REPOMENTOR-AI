"""
JWT (JSON Web Token) creation and verification helpers.

TaskFlow uses stateless JWT access tokens: on successful login, the server
signs a token containing the user's id and email, valid for 60 minutes.
Every protected endpoint verifies this token via the `get_current_user`
dependency in `app/utils/security.py`.
"""
import datetime
from typing import Any, Dict

import jwt

SECRET_KEY = "CHANGE_ME_IN_PRODUCTION"  # noqa: S105 - placeholder for demo purposes
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(user_id: str, email: str) -> str:
    """Create a signed JWT access token for an authenticated user."""
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT access token. Raises jwt.PyJWTError if invalid/expired."""
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
