"""
Rate Limiter - Simple rate limiter
"""

import time
from typing import Dict, List
import asyncio


class RateLimiter:
    """Simple rate limiter"""
    
    def __init__(self):
        self._windows: Dict[str, List[float]] = {}
        self._lock = asyncio.Lock()
    
    async def check(self, key: str, limit: int, window: int = 60) -> bool:
        """Check if rate limit is exceeded"""
        async with self._lock:
            now = time.time()
            if key not in self._windows:
                self._windows[key] = []
            
            self._windows[key] = [t for t in self._windows[key] if now - t < window]
            
            if len(self._windows[key]) >= limit:
                return False
            
            self._windows[key].append(now)
            return True
    
    async def reset(self, key: str) -> None:
        """Reset rate limit"""
        async with self._lock:
            if key in self._windows:
                del self._windows[key]
