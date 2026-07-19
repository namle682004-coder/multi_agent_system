"""Simple circuit breaker for worker retry flows."""

from __future__ import annotations

import time
from typing import Optional


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, reset_timeout: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failure_count = 0
        self.open_until: Optional[float] = None

    def allow_request(self) -> bool:
        if self.open_until is not None and time.time() < self.open_until:
            return False
        if self.open_until is not None and time.time() >= self.open_until:
            self.open_until = None
            self.failure_count = 0
        return True

    def record_success(self) -> None:
        self.failure_count = 0
        self.open_until = None

    def record_failure(self) -> None:
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.open_until = time.time() + self.reset_timeout
