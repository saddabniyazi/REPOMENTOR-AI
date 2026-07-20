"""User profile endpoints (protected by JWT)."""
from fastapi import APIRouter, Depends

from app.models.user import USER_DB
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me")
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """Return the authenticated user's profile. Requires a valid JWT."""
    user = USER_DB.get(current_user["sub"])
    if not user:
        return {"error": "User not found"}
    return {"id": user.id, "email": user.email, "full_name": user.full_name}
