"""
FastAPI dependency that extracts and verifies the current user from the
`Authorization: Bearer <token>` header, using the JWT helpers in
`jwt_handler.py`.
"""
from fastapi import Header, HTTPException
import jwt

from app.utils.jwt_handler import decode_access_token


def get_current_user(authorization: str = Header(...)) -> dict:
    """
    Protected-route dependency: validates the bearer token and returns the
    decoded user claims, or raises 401 if missing/invalid/expired.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header.")

    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    return payload
