"""Authentication endpoints: register and login."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from app.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str = ""


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", status_code=201)
def register(payload: RegisterRequest):
    """Create a new user account."""
    try:
        user = register_user(payload.email, payload.password, payload.full_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": user.id, "email": user.email}


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    """
    Authenticate a user and return a JWT access token.
    This is the main login flow — see `auth_service.authenticate_user`.
    """
    try:
        token = authenticate_user(payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    return TokenResponse(access_token=token)
