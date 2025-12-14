from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models.user import User
from app.schemas.user import (
    RegisterUserRequest,
    RegisterUserResponse,
    RegisterResponse,
    MeResponse,
)
from app.services.user_service import UserService

router = APIRouter(tags=["auth"])  # keep no prefix; define full paths below


def get_user_service() -> UserService:
    from app.main import user_service

    return user_service


def _set_session(
    request: Request, *, user: User, login_at: Optional[datetime] = None
) -> None:
    # SessionMiddleware provides request.session (stored in an httpOnly cookie)
    request.session["user_id"] = str(user.id)
    request.session["email"] = user.email
    request.session["nickname"] = user.nickname
    request.session["login_at"] = (
        (login_at or datetime.now(timezone.utc)).isoformat()
    )


@router.post("/auth/register", response_model=RegisterResponse)
def auth_register(
    request: Request,
    payload: RegisterUserRequest,
    service: UserService = Depends(get_user_service),
) -> dict:
    """Register (or re-register) a user and create a session cookie."""
    user = service.register(payload)
    _set_session(request, user=user)
    # Return both legacy fields and the full user for compatibility
    return {"ok": True, "status": "ok", "user_id": str(user.id), "user": user}


@router.get("/auth/me", response_model=MeResponse)
def auth_me(
    request: Request,
    service: UserService = Depends(get_user_service),
):
    """Return the currently logged-in user identity from session."""
    user_id = request.session.get("user_id")
    email = request.session.get("email")
    if not user_id or not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not logged in",
        )

    user = service.get_by_email(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not logged in",
        )

    service.touch(email)
    return {
        "ok": True,
        "user": user,
    }


@router.post("/auth/logout")
def auth_logout(request: Request):
    """Clear the session cookie."""
    request.session.clear()
    return {"ok": True}
