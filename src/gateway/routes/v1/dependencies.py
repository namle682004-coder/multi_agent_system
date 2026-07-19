from __future__ import annotations
"""
FastAPI route dependencies — get_current_user (đã có sẵn, giữ nguyên
logic gốc) + bổ sung get_current_actor (chấp nhận JWT HOẶC API key, vì
mày xác nhận cần cả 2 auth strategy).

LƯU Ý ĐẶT TÊN: file này khác hoàn toàn gateway/dependencies/containers.py
(DI container cho service instances). File này là FastAPI Depends() cho
từng route — request-scoped, không phải singleton service.
"""

import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.exceptions import UnauthorizedError
from core.logging import get_logger
from core.models.user import User

logger = get_logger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Giữ nguyên logic gốc — auth bắt buộc qua JWT Bearer token."""
    from gateway.auth.jwt_handler import decode_access_token
    from sqlalchemy import select

    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


async def get_current_user_via_api_key(
    api_key: str | None = Depends(api_key_header),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Auth qua X-API-Key header — dùng cho machine-to-machine/third-party."""
    from gateway.auth.api_key import APIKeyService
    from sqlalchemy import select

    if api_key is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing X-API-Key header")

    service = APIKeyService(db)
    key_record = await service.verify_key(api_key)

    if key_record is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired API key")

    result = await db.execute(select(User).where(User.id == key_record.user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


async def get_current_actor(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    api_key: str | None = Depends(api_key_header),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Chấp nhận JWT Bearer HOẶC X-API-Key — dùng cho route mà cả user lẫn
    third-party đều cần gọi được (ví dụ POST /v1/documents).
    Thử JWT trước, fallback API key nếu không có Bearer header.
    """
    if credentials is not None:
        return await get_current_user(credentials=credentials, db=db)

    if api_key is not None:
        return await get_current_user_via_api_key(api_key=api_key, db=db)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Provide either Authorization: Bearer <token> or X-API-Key header",
    )


async def get_db_session(db: AsyncSession = Depends(get_db)) -> AsyncSession:
    return db