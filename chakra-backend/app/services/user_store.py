from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from app.models.user import User


class UserStore:
    """
    Simple JSON-backed user store.
    """

    def __init__(self, path: Path):
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self._path.write_text("[]", encoding="utf-8")
        self._users: Dict[str, User] = {}
        self._load()

    def _load(self) -> None:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raw = []

        for item in raw:
            try:
                user = User(**item)
                self._users[user.email.lower()] = user
            except Exception:
                continue

    def _persist(self) -> None:
        payload: List[dict] = [user.model_dump() for user in self._users.values()]
        self._path.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")

    def upsert(self, email: str, nickname: str) -> User:
        key = email.lower()
        existing = self._users.get(key)
        now = datetime.now(timezone.utc)
        if existing:
            existing.nickname = nickname
            existing.last_seen = now
            self._persist()
            return existing

        user = User(email=email, nickname=nickname, created_at=now, last_seen=now)
        self._users[key] = user
        self._persist()
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        return self._users.get(email.lower())

    def touch(self, email: str) -> Optional[User]:
        user = self.get_by_email(email)
        if user:
            user.last_seen = datetime.now(timezone.utc)
            self._persist()
        return user

    def list_users(self) -> List[User]:
        return list(self._users.values())
