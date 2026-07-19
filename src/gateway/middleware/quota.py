"""Quota Middleware"""

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from ..services.quota.checker import QuotaChecker

quota_service = QuotaChecker()


class QuotaMiddleware(BaseHTTPMiddleware):
    """Check quota before processing request"""
    
    PUBLIC_PATHS = ["/", "/health", "/docs", "/openapi.json", "/redoc"]
    
    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(p) for p in self.PUBLIC_PATHS):
            return await call_next(request)
        
        # Get user ID from authenticated user
        user = getattr(request.state, "user", None)
        if not user:
            return await call_next(request)
        
        user_id = user.get("id")
        
        allowed, remaining = await quota_service.check_quota(user_id)
        
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Quota exceeded for today"
            )
        
        response = await call_next(request)
        response.headers["X-Quota-Remaining"] = str(remaining)
        response.headers["X-Quota-Limit"] = str(1000)
        
        return response