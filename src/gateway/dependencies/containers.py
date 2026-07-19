"""
DI container — quản lý lifecycle của service instances dùng chung
"""

from functools import lru_cache
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


# Rate limiter đơn giản (in-memory)
class RedisRateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self):
        self._limits = {}
    
    async def check(self, key: str, limit: int, window: int = 60) -> bool:
        import time
        now = time.time()
        if key not in self._limits:
            self._limits[key] = []
        self._limits[key] = [t for t in self._limits[key] if now - t < window]
        if len(self._limits[key]) >= limit:
            return False
        self._limits[key].append(now)
        return True
    
    async def get_remaining(self, key: str, limit: int, window: int = 60) -> int:
        import time
        now = time.time()
        if key not in self._limits:
            return limit
        self._limits[key] = [t for t in self._limits[key] if now - t < window]
        return max(0, limit - len(self._limits[key]))


def get_rate_limiter() -> RedisRateLimiter:
    """Get rate limiter instance"""
    return RedisRateLimiter()


class ServiceContainer:
    """Simple service container"""
    
    def __init__(self) -> None:
        self._rate_limiter: RedisRateLimiter | None = None

    @property
    def rate_limiter(self) -> RedisRateLimiter:
        if self._rate_limiter is None:
            self._rate_limiter = get_rate_limiter()
        return self._rate_limiter


@lru_cache
def get_container() -> ServiceContainer:
    """Get container instance (singleton)"""
    return ServiceContainer()
