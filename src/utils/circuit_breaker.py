"""
Circuit Breaker - Simple circuit breaker
"""

import time
from typing import Any


class CircuitBreaker:
    """Simple circuit breaker"""
    
    def __init__(self, name: str, failure_threshold: int = 5, timeout: int = 60):
        self.name = name
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.is_open = False
        self.last_failure_time = 0
    
    async def call(self, func, *args, **kwargs) -> Any:
        """Execute function with circuit breaker"""
        if self.is_open:
            if time.time() - self.last_failure_time > self.timeout:
                self.is_open = False
                self.failures = 0
            else:
                raise Exception(f"Circuit breaker '{self.name}' is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self.failures = 0
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure_time = time.time()
            if self.failures >= self.failure_threshold:
                self.is_open = True
            raise e
    
    def reset(self) -> None:
        """Reset circuit breaker"""
        self.failures = 0
        self.is_open = False
