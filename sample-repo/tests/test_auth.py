"""Basic unit tests for the auth service (register + login flow)."""
from app.models.user import USER_DB
from app.services.auth_service import authenticate_user, register_user


def test_register_and_login():
    USER_DB.clear()
    user = register_user("test@example.com", "password123", "Test User")
    assert user.email == "test@example.com"

    token = authenticate_user("test@example.com", "password123")
    assert isinstance(token, str) and len(token) > 0


def test_login_with_wrong_password_fails():
    USER_DB.clear()
    register_user("test2@example.com", "correct-password")
    try:
        authenticate_user("test2@example.com", "wrong-password")
        assert False, "Expected ValueError for invalid credentials"
    except ValueError:
        pass
