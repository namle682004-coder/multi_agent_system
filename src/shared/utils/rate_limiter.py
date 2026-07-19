"""
Rate Limiter - Simple in-memory rate limiter
"""

import time
from typing import Dict, List, Optional
from collections import defaultdict
import asyncio


class RateLimiter:
    """Simple rate limiter with sliding window"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self._windows: Dict[str, List[float]] = defaultdict(list)
        self._lock = asyncio.Lock()
    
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
        async with self._lock:
            now = time.time()
            self._windows[key] = [t for t in self._windows[key] if now - t < window]
            
            if len(self._windows[key]) >= limit:
                return False
            
            self._windows[key].append(now)
            return True
    
    async def reset(self, key: str) -> None:
        """Reset rate limit for a key"""
        async with self._lock:
            if key in self._windows:
                del self._windows[key]
    
    async def get_remaining(self, key: str, limit: int, window: int = 60) -> int:
        """Get remaining requests allowed"""
        async with self._lock:
            now = time.time()
            self._windows[key] = [t for t in self._windows[key] if now - t < window]
            return max(0, limit - len(self._windows[key]))
    
    def clear(self) -> None:
        """Clear all rate limit data"""
        self._windows.clear()
