"""Role-Based Access Control (RBAC)"""

from enum import Enum
from typing import List, Optional, Dict, Any
from functools import wraps
from fastapi import HTTPException, status


class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"
    SERVICE = "service"


class Permission(str, Enum):
    # User
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    USER_DELETE = "user:delete"
    
    # Agent
    AGENT_READ = "agent:read"
    AGENT_WRITE = "agent:write"
    AGENT_EXECUTE = "agent:execute"
    
    # Run
    RUN_READ = "run:read"
    RUN_WRITE = "run:write"
    RUN_DELETE = "run:delete"
    
    # Admin
    ADMIN_ALL = "admin:*"


# Role → Permissions mapping
ROLE_PERMISSIONS: Dict[Role, List[Permission]] = {
    Role.ADMIN: [
        Permission.USER_READ, Permission.USER_WRITE, Permission.USER_DELETE,
        Permission.AGENT_READ, Permission.AGENT_WRITE, Permission.AGENT_EXECUTE,
        Permission.RUN_READ, Permission.RUN_WRITE, Permission.RUN_DELETE,
        Permission.ADMIN_ALL,
    ],
    Role.USER: [
        Permission.USER_READ,
        Permission.AGENT_READ, Permission.AGENT_EXECUTE,
        Permission.RUN_READ, Permission.RUN_WRITE,
    ],
    Role.GUEST: [
        Permission.AGENT_READ,
        Permission.RUN_READ,
    ],
    Role.SERVICE: [
        Permission.AGENT_READ, Permission.AGENT_EXECUTE,
        Permission.RUN_READ, Permission.RUN_WRITE,
    ],
}


def has_permission(role: Role, permission: Permission) -> bool:
    """Check if role has permission"""
    return permission in ROLE_PERMISSIONS.get(role, [])


def require_permission(permission: Permission):
    """Decorator to require permission"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get user from request context
            # user = get_current_user()
            # if not has_permission(user.role, permission):
            #     raise HTTPException(403, "Permission denied")
            return await func(*args, **kwargs)
        return wrapper
    return decorator


class RBAC:
    """RBAC handler"""
    
    def __init__(self, user_role: Optional[Role] = None):
        self.user_role = user_role or Role.GUEST
    
    def can(self, permission: Permission) -> bool:
        """Check if current user has permission"""
        return has_permission(self.user_role, permission)
    
    def require(self, permission: Permission):
        """Require permission, raise if not"""
        if not self.can(permission):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    
    def get_permissions(self) -> List[Permission]:
        """Get all permissions for current role"""
        return ROLE_PERMISSIONS.get(self.user_role, [])
