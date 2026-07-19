"""Usage Middleware"""

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from ..services.usage import UsageService

usage_service = UsageService()


class UsageMiddleware(BaseHTTPMiddleware):
    """Track API usage"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration_ms = (time.time() - start_time) * 1000
        
        # Track usage
        user = getattr(request.state, "user", None)
        if user:
            await usage_service.track(
                user_id=user.get("id"),
                endpoint=request.url.path,
                method=request.method,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
        
        return response