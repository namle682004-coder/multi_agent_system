"""Auth Middleware - Supports API Key + JWT"""

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from src.core.security import verify_token
from src.config.settings import settings
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """Authentication middleware"""
    
    PUBLIC_PATHS = {
        "/api/v1/health",
        "/api/v1/metrics",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/refresh",
        "/docs",
        "/redoc",
        "/openapi.json",
    }
    
    def __init__(self, app):
        super().__init__(app)
        self.api_key = getattr(settings, "API_KEY", "dev-api-key-123")
        logger.info(f"AuthMiddleware initialized with API_KEY: {self.api_key[:10]}...")
    
    async def dispatch(self, request: Request, call_next):
        # Skip public paths
        if request.url.path in self.PUBLIC_PATHS:
            return await call_next(request)
        
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            # Try X-API-Key header
            api_key = request.headers.get("X-API-Key")
            if api_key and api_key == self.api_key:
                request.state.user_id = "api_user"
                request.state.auth_type = "api_key"
                return await call_next(request)
            raise HTTPException(status_code=401, detail="Missing authorization")
        
        # Check if it's API Key in Bearer format
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            
            # Try API Key first
            if token == self.api_key:
                request.state.user_id = "api_user"
                request.state.auth_type = "api_key"
                logger.debug(f"API Key auth: {request.client.host}")
                return await call_next(request)
            
            # Try JWT
            try:
                payload = verify_token(token)
                request.state.user_id = payload.get("sub")
                request.state.user_email = payload.get("email")
                request.state.user_role = payload.get("role", "user")
                request.state.auth_type = "jwt"
                logger.debug(f"JWT auth: {request.state.user_email}")
                return await call_next(request)
            except HTTPException:
                raise
            except Exception as e:
                logger.warning(f"JWT validation failed: {e}")
                raise HTTPException(status_code=401, detail="Invalid token")
        
        raise HTTPException(status_code=401, detail="Invalid authorization scheme")
