"""Rate Limit Middleware - Direct implementation"""

import time
from typing import Dict, Optional
from collections import defaultdict
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware"""
    
    def __init__(self, app, config: Optional[dict] = None):
        super().__init__(app)
        self.config = config or {}
        self._windows: Dict[str, list] = defaultdict(list)
        self.limit = self.config.get("rate_limit_per_minute", 60)
        self.window = self.config.get("rate_limit_window", 60)
        
        self.public_paths = {
            "/api/v1/health",
            "/api/v1/metrics",
            "/api/v1/auth/register",
            "/api/v1/auth/login",
            "/api/v1/auth/refresh",
            "/docs",
            "/redoc",
            "/openapi.json",
        }
    
    async def _check_limit(self, key: str) -> bool:
        now = time.time()
        self._windows[key] = [t for t in self._windows[key] if now - t < self.window]
        if len(self._windows[key]) >= self.limit:
            return False
        self._windows[key].append(now)
        return True
    
    async def _get_remaining(self, key: str) -> int:
        now = time.time()
        self._windows[key] = [t for t in self._windows[key] if now - t < self.window]
        return max(0, self.limit - len(self._windows[key]))
    
    async def dispatch(self, request: Request, call_next):
        if request.url.path in self.public_paths:
            return await call_next(request)
        
        client_id = request.headers.get("X-API-Key") or request.client.host
        
        if not await self._check_limit(client_id):
            logger.warning(f"Rate limit exceeded for {client_id}")
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Limit: {self.limit} requests per {self.window}s"
            )
        
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.limit)
        response.headers["X-RateLimit-Remaining"] = str(await self._get_remaining(client_id))
        response.headers["X-RateLimit-Reset"] = str(int(time.time()) + self.window)
        
        return response
