from typing import List, Optional

from app.models.user import User
from app.schemas.user import RegisterUserRequest
from app.services.user_store import UserStore


class UserService:
    """
    User service backed by UserStore.
    """

    def __init__(self, store: UserStore) -> None:
        self._store = store

    def register(self, payload: RegisterUserRequest) -> User:
        return self._store.upsert(payload.email, payload.nickname)

    def get_by_email(self, email: str) -> Optional[User]:
        return self._store.get_by_email(email)

    def touch(self, email: str) -> Optional[User]:
        return self._store.touch(email)

    def list_users(self) -> List[User]:
        return self._store.list_users()
