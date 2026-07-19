"""Rate-limited semaphore for controlled concurrency.

Provides :class:`RateLimitedSemaphore`, which wraps ``asyncio.Semaphore``
with an optional token-bucket rate limiter to prevent burst traffic from
overwhelming downstream services.
"""
from __future__ import annotations

import asyncio
import time
from typing import Optional

from loguru import logger

__all__ = ["RateLimitedSemaphore"]


class _TokenBucket:
    """Thread-safe token bucket for rate limiting.

    Tokens are replenished continuously at *rate_per_second*.  The bucket
    capacity equals the initial *capacity* (i.e. one second's worth of tokens).

    Args:
        rate_per_second: Maximum sustained call rate.
        capacity: Maximum burst size (defaults to ``rate_per_second``).
    """

    def __init__(self, rate_per_second: float, capacity: Optional[float] = None) -> None:
        self._rate = rate_per_second
        self._capacity = capacity if capacity is not None else rate_per_second
        self._tokens = self._capacity
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Block until a token is available, then consume it."""
        async with self._lock:
            while True:
                now = time.monotonic()
                elapsed = now - self._last_refill
                self._tokens = min(
                    self._capacity, self._tokens + elapsed * self._rate
                )
                self._last_refill = now

                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return

                # Wait until the next token is available
                wait_time = (1.0 - self._tokens) / self._rate
                await asyncio.sleep(wait_time)


class RateLimitedSemaphore:
    """Async context manager that limits concurrency and, optionally, call rate.

    Usage::

        sem = RateLimitedSemaphore(max_concurrent=5, rate_per_second=10.0)

        async with sem:
            await call_downstream_api()

    Args:
        max_concurrent: Maximum number of coroutines allowed to hold the
            semaphore simultaneously.
        rate_per_second: Optional sustained call rate limit.  When set, a
            token-bucket algorithm prevents bursting beyond this rate.
    """

    def __init__(
        self,
        max_concurrent: int,
        rate_per_second: Optional[float] = None,
    ) -> None:
        if max_concurrent <= 0:
            raise ValueError("max_concurrent must be a positive integer")
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._bucket: Optional[_TokenBucket] = (
            _TokenBucket(rate_per_second) if rate_per_second is not None else None
        )
        self._max_concurrent = max_concurrent
        self._rate_per_second = rate_per_second
        logger.debug(
            "RateLimitedSemaphore created: max_concurrent={} rate_per_second={}",
            max_concurrent, rate_per_second,
        )

    async def __aenter__(self) -> "RateLimitedSemaphore":
        """Acquire the semaphore (and consume a rate-limit token if configured)."""
        await self._semaphore.acquire()
        if self._bucket is not None:
            try:
                await self._bucket.acquire()
            except Exception:
                # Release the semaphore if bucket acquisition fails
                self._semaphore.release()
                raise
        return self

    async def __aexit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        """Release the semaphore."""
        self._semaphore.release()

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    @property
    def available(self) -> int:
        """Number of slots currently available in the semaphore."""
        return self._semaphore._value  # type: ignore[attr-defined]

    def __repr__(self) -> str:
        return (
            f"RateLimitedSemaphore(max_concurrent={self._max_concurrent}, "
            f"rate_per_second={self._rate_per_second}, available={self.available})"
        )
