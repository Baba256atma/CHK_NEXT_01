from typing import Optional

from pydantic import BaseModel, EmailStr

from app.models.user import User


class RegisterUserRequest(BaseModel):
    email: EmailStr
    nickname: str


class RegisterUserResponse(BaseModel):
    status: str = "ok"
    user_id: str


class RegisterResponse(BaseModel):
    ok: bool = True
    status: str = "ok"
    user: Optional[User] = None
    user_id: Optional[str] = None


class MeResponse(BaseModel):
    ok: bool = True
    user: User
