from __future__ import annotations
"""
Rate limiter — sliding window log algorithm qua Redis sorted set.
Chính xác hơn fixed window (không có vấn đề "burst ở biên window"),
chi phí: mỗi check là 1 ZADD + ZREMRANGEBYSCORE + ZCARD (vẫn O(log N),
đủ nhanh cho rate limit).

Limit theo 2 chiều: user_id (nếu đã auth) và IP (luôn có) — request có
cả 2 phải pass cả 2 limit.
"""

import os
import time

import redis.asyncio as redis

from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

REDIS_URL = os.environ.get("RATELIMIT_REDIS_URL", os.environ.get("REDIS_URL", "redis://localhost:6379/0"))

# Default limits — override per-route nếu cần (ví dụ endpoint research tốn
# compute nhiều nên limit thấp hơn endpoint đọc thông thường).
DEFAULT_LIMIT = int(os.environ.get("RATE_LIMIT_DEFAULT_REQUESTS", "100"))
DEFAULT_WINDOW_SECONDS = int(os.environ.get("RATE_LIMIT_DEFAULT_WINDOW", "60"))

_redis_client: redis.Redis | None = None


def _get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    return _redis_client


class RateLimitResult:
    def __init__(self, allowed: bool, remaining: int, limit: int, reset_after_seconds: float) -> None:
        self.allowed = allowed
        self.remaining = remaining
        self.limit = limit
        self.reset_after_seconds = reset_after_seconds


class RedisRateLimiter:
    def __init__(self, redis_client: redis.Redis | None = None) -> None:
        self._redis = redis_client or _get_redis()

    async def check(
        self,
        key: str,
        limit: int = DEFAULT_LIMIT,
        window_seconds: int = DEFAULT_WINDOW_SECONDS,
    ) -> RateLimitResult:
        """
        Sliding window check. key nên là 1 trong:
            f"ratelimit:user:{user_id}"
            f"ratelimit:ip:{ip_address}"
            f"ratelimit:apikey:{api_key_prefix}"

        Không raise — caller (middleware) tự quyết định block hay không
        dựa trên .allowed.
        """
        now = time.time()
        window_start = now - window_seconds
        redis_key = f"ratelimit:{key}"

        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.zremrangebyscore(redis_key, 0, window_start)
            pipe.zcard(redis_key)
            pipe.zadd(redis_key, {str(now): now})
            pipe.expire(redis_key, window_seconds)
            _, current_count, _, _ = await pipe.execute()

        # current_count là count TRƯỚC khi thêm request hiện tại
        allowed = current_count < limit
        remaining = max(limit - current_count - 1, 0)

        if not allowed:
            # Request này bị reject nhưng đã bị ZADD vào set — rollback
            await self._redis.zremrangebyscore(redis_key, now, now)
            logger.warning("rate limit exceeded for key=%s (limit=%d/%ds)", key, limit, window_seconds)

        return RateLimitResult(
            allowed=allowed,
            remaining=remaining,
            limit=limit,
            reset_after_seconds=window_seconds,
        )

    async def reset(self, key: str) -> None:
        """Dùng cho test hoặc admin override."""
        await self._redis.delete(f"ratelimit:{key}")


_default_limiter: RedisRateLimiter | None = None


def get_rate_limiter() -> RedisRateLimiter:
    global _default_limiter
    if _default_limiter is None:
        _default_limiter = RedisRateLimiter()
    return _default_limiter