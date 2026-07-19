from __future__ import annotations
"""
JWT handler — issue và verify access/refresh token.

Convention: access token sống ngắn (15 phút), refresh token sống dài
(7 ngày) và được rotate mỗi lần dùng (refresh token cũ bị revoke ngay
khi cấp token mới — chống replay attack nếu refresh token bị lộ).

TODO: secret/expiry hiện đọc qua os.environ. Nếu project có
core.config.Settings (pydantic-settings), thay bằng settings.JWT_SECRET.
"""

import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt as pyjwt

from core.logging import get_logger

logger = get_logger(__name__)

JWT_SECRET = os.environ.get("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = int(os.environ.get("JWT_ACCESS_EXPIRE", "900"))      # 15 phút
REFRESH_TOKEN_EXPIRE_SECONDS = int(os.environ.get("JWT_REFRESH_EXPIRE", "604800"))  # 7 ngày

if not JWT_SECRET:
    logger.warning(
        "JWT_SECRET không được set qua env — dùng giá trị insecure mặc định, "
        "KHÔNG dùng cho production."
    )
    JWT_SECRET = "insecure-dev-only-secret-change-me"


class TokenType:
    ACCESS = "access"
    REFRESH = "refresh"


def _build_payload(
    user_id: uuid.UUID | str,
    token_type: str,
    expire_seconds: int,
    extra_claims: dict[str, Any] | None = None,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": now,
        "exp": now + timedelta(seconds=expire_seconds),
        "jti": str(uuid.uuid4()),  # unique token id — dùng để revoke cụ thể 1 token
    }
    if extra_claims:
        payload.update(extra_claims)
    return payload


def create_access_token(
    user_id: uuid.UUID | str,
    org_id: uuid.UUID | str | None = None,
    role: str | None = None,
) -> str:
    extra = {}
    if org_id is not None:
        extra["org_id"] = str(org_id)
    if role is not None:
        extra["role"] = role

    payload = _build_payload(user_id, TokenType.ACCESS, ACCESS_TOKEN_EXPIRE_SECONDS, extra)
    return pyjwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def create_refresh_token(user_id: uuid.UUID | str) -> str:
    payload = _build_payload(user_id, TokenType.REFRESH, REFRESH_TOKEN_EXPIRE_SECONDS)
    return pyjwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def create_token_pair(
    user_id: uuid.UUID | str,
    org_id: uuid.UUID | str | None = None,
    role: str | None = None,
) -> dict[str, str]:
    return {
        "access_token": create_access_token(user_id, org_id, role),
        "refresh_token": create_refresh_token(user_id),
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_SECONDS,
    }


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any] | None:
    """
    Decode + verify token. Trả về None nếu invalid/expired thay vì raise —
    call site (dependencies.py) tự quyết định raise HTTPException 401.
    """
    try:
        payload = pyjwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except pyjwt.ExpiredSignatureError:
        logger.debug("token expired")
        return None
    except pyjwt.InvalidTokenError as e:
        logger.debug("invalid token: %s", e)
        return None

    if expected_type is not None and payload.get("type") != expected_type:
        logger.warning("token type mismatch: expected=%s got=%s", expected_type, payload.get("type"))
        return None

    return payload


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Giữ tên hàm này khớp với import có sẵn ở agent_service/.../dependencies.py"""
    return decode_token(token, expected_type=TokenType.ACCESS)


def decode_refresh_token(token: str) -> dict[str, Any] | None:
    return decode_token(token, expected_type=TokenType.REFRESH)