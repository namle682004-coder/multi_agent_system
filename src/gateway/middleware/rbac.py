from __future__ import annotations
"""
RBAC — role-based access control. 3 role khớp với security model trong
doc kiến trúc: user (default), admin (toàn quyền hệ thống), org_admin
(quản lý org của mình, không phải toàn hệ thống).

Permission được định nghĩa tĩnh per-role (không dynamic per-user) để
giữ đơn giản — nếu sau này cần fine-grained permission, đây là chỗ mở
rộng thành bảng permissions trong DB thay vì hardcode dict.
"""

from enum import Enum
from typing import Callable

from fastapi import Depends, HTTPException, status

from core.logging import get_logger
from core.models.user import User

logger = get_logger(__name__)


class Role(str, Enum):
    USER = "user"
    ORG_ADMIN = "org_admin"
    ADMIN = "admin"


class Permission(str, Enum):
    # Resource-level
    READ_OWN_DATA = "read_own_data"
    WRITE_OWN_DATA = "write_own_data"
    READ_ORG_DATA = "read_org_data"
    MANAGE_ORG_USERS = "manage_org_users"
    MANAGE_ORG_BILLING = "manage_org_billing"
    # System-level
    READ_ALL_DATA = "read_all_data"
    MANAGE_SYSTEM = "manage_system"


ROLE_PERMISSIONS: dict[Role, set[Permission]] = {
    Role.USER: {
        Permission.READ_OWN_DATA,
        Permission.WRITE_OWN_DATA,
    },
    Role.ORG_ADMIN: {
        Permission.READ_OWN_DATA,
        Permission.WRITE_OWN_DATA,
        Permission.READ_ORG_DATA,
        Permission.MANAGE_ORG_USERS,
        Permission.MANAGE_ORG_BILLING,
    },
    Role.ADMIN: {
        Permission.READ_OWN_DATA,
        Permission.WRITE_OWN_DATA,
        Permission.READ_ORG_DATA,
        Permission.MANAGE_ORG_USERS,
        Permission.MANAGE_ORG_BILLING,
        Permission.READ_ALL_DATA,
        Permission.MANAGE_SYSTEM,
    },
}


def has_permission(role: str | Role, permission: Permission) -> bool:
    try:
        role_enum = Role(role) if isinstance(role, str) else role
    except ValueError:
        logger.warning("unknown role string: %s", role)
        return False
    return permission in ROLE_PERMISSIONS.get(role_enum, set())


def require_permission(permission: Permission) -> Callable:
    """
    Factory tạo FastAPI dependency check permission. Dùng trong route:

        @router.delete("/users/{id}")
        async def delete_user(
            user: User = Depends(get_current_user),
            _: None = Depends(require_permission(Permission.MANAGE_ORG_USERS)),
        ):
            ...

    Import get_current_user cục bộ trong factory (không phải module-level)
    để tránh circular import: dependencies.py có thể import rbac.py cho
    permission check, còn rbac.py cần get_current_user từ dependencies.py.
    """
    from gateway.routes.v1.dependencies import get_current_user

    def _checker(current_user: User = Depends(get_current_user)) -> None:
        role = getattr(current_user, "role", Role.USER.value)
        if not has_permission(role, permission):
            logger.warning(
                "permission denied: user=%s role=%s required=%s",
                current_user.id, role, permission,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission: {permission.value}",
            )

    return _checker


def require_role(*allowed_roles: Role) -> Callable:
    """Variant đơn giản hơn — check role trực tiếp thay vì permission."""
    from gateway.routes.v1.dependencies import get_current_user

    def _checker(current_user: User = Depends(get_current_user)) -> None:
        role = getattr(current_user, "role", Role.USER.value)
        try:
            role_enum = Role(role)
        except ValueError:
            role_enum = Role.USER

        if role_enum not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {[r.value for r in allowed_roles]}",
            )

    return _checker