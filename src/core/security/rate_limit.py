"""Rate Limit - Legacy import (redirect to RateLimiter)"""

# Để tương thích với code cũ
from . import RateLimiter

RateLimitHandler = RateLimiter

__all__ = ["RateLimiter", "RateLimitHandler"]
