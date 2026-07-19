from __future__ import annotations
"""
Auth service layer — business logic cho login/refresh. Route handler
(routes/v1/auth.py) chỉ gọi vào đây, không tự verify password hay tạo
token trực tiếp.

Refresh token rotation: mỗi refresh token chỉ dùng được 1 lần. Khi verify
xong, jti cũ bị thêm vào Redis blacklist (TTL = thời gian còn lại của
token) để chặn replay nếu token bị đánh cắp.
"""

import os
import uuid

import bcrypt
import redis.asyncio as redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import UnauthorizedError
from core.logging import get_logger
from core.models.user import User

from .jwt_handler import create_token_pair, decode_refresh_token

logger = get_logger(__name__)

REDIS_URL = os.environ.get("GATEWAY_REDIS_URL", os.environ.get("REDIS_URL", "redis://localhost:6379/0"))

_redis_client: redis.Redis | None = None


def _get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    return _redis_client


def _blacklist_key(jti: str) -> str:
    return f"gateway:auth:revoked_jti:{jti}"


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._redis = _get_redis()

    async def login(self, email: str, password: str) -> dict[str, str]:
        result = await self._db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user is None or not user.is_active:
            # Cố tình không phân biệt "user không tồn tại" vs "sai password"
            # trong message — tránh user enumeration.
            raise UnauthorizedError("Invalid email or password")

        if not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")

        org_id = getattr(user, "org_id", None)
        role = getattr(user, "role", None)

        return create_token_pair(user.id, org_id=org_id, role=role)

    async def refresh(self, refresh_token: str) -> dict[str, str]:
        payload = decode_refresh_token(refresh_token)
        if payload is None:
            raise UnauthorizedError("Invalid or expired refresh token")

        jti = payload["jti"]
        if await self._is_revoked(jti):
            logger.warning("attempted reuse of revoked refresh token jti=%s", jti)
            raise UnauthorizedError("Refresh token has already been used")

        user_id = uuid.UUID(payload["sub"])
        result = await self._db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if user is None or not user.is_active:
            raise UnauthorizedError("User not found or inactive")

        # Revoke token cũ ngay (rotation) trước khi issue token mới
        await self._revoke(jti, ttl_seconds=max(int(payload["exp"]) - int(payload["iat"]), 1))

        org_id = getattr(user, "org_id", None)
        role = getattr(user, "role", None)
        return create_token_pair(user.id, org_id=org_id, role=role)

    async def logout(self, refresh_token: str) -> None:
        """Revoke refresh token ngay khi user logout chủ động."""
        payload = decode_refresh_token(refresh_token)
        if payload is not None:
            jti = payload["jti"]
            ttl = max(int(payload["exp"]) - int(payload["iat"]), 1)
            await self._revoke(jti, ttl_seconds=ttl)

    async def _is_revoked(self, jti: str) -> bool:
        return bool(await self._redis.exists(_blacklist_key(jti)))

    async def _revoke(self, jti: str, ttl_seconds: int) -> None:
        await self._redis.set(_blacklist_key(jti), "1", ex=ttl_seconds)