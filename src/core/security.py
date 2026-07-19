"""Security utilities - Rate limiting, API key validation"""

from typing import Dict, Any, Optional
from datetime import datetime
import time


class RateLimitHandler:
    """Handle rate limiting logic"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._limits: Dict[str, list] = {}
    
    async def check(self, key: str, limit: int, window: int = 60) -> bool:
        """
        Check if rate limit is exceeded
        
        Args:
            key: Unique identifier (user_id, ip, etc.)
            limit: Max requests in window
            window: Time window in seconds
            
        Returns:
            True if allowed, False if rate limited
        """
        now = time.time()
        
        if key not in self._limits:
            self._limits[key] = []
        
        # Clean old entries
        self._limits[key] = [t for t in self._limits[key] if now - t < window]
        
        if len(self._limits[key]) >= limit:
            return False
        
        self._limits[key].append(now)
        return True
    
    async def get_remaining(self, key: str, limit: int, window: int = 60) -> int:
        """Get remaining requests allowed"""
        now = time.time()
        
        if key not in self._limits:
            return limit
        
        self._limits[key] = [t for t in self._limits[key] if now - t < window]
        return max(0, limit - len(self._limits[key]))
    
    async def reset(self, key: str) -> None:
        """Reset rate limit for a key"""
        if key in self._limits:
            del self._limits[key]
