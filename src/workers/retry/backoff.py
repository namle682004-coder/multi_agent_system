"""Retry helpers for worker execution."""

from __future__ import annotations

import asyncio
from typing import Any, Callable, Optional


class MaxRetriesExceededError(RuntimeError):
    """Raised when a task exceeds the allowed retry count."""


class RetryHandler:
    def __init__(self, max_retries: int = 3, backoff_factor: float = 2.0, initial_delay: float = 1.0) -> None:
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.initial_delay = initial_delay

    async def execute(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        last_error: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt >= self.max_retries:
                    raise MaxRetriesExceededError(str(exc)) from exc
                await asyncio.sleep(self.initial_delay * (self.backoff_factor**attempt))
        if last_error is not None:
            raise MaxRetriesExceededError(str(last_error))
        raise MaxRetriesExceededError("retry failed")
