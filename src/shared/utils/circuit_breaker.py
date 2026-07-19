"""
Circuit Breaker - Circuit breaker pattern for external services
"""

import time
from typing import Optional, Dict, Any, Callable
import logging

logger = logging.getLogger(__name__)


class CircuitBreaker:
    """
    Circuit breaker pattern
    
    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Failing, requests are blocked
    - HALF_OPEN: Testing if service is recovered
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        half_open_max_attempts: int = 1,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_attempts = half_open_max_attempts
        
        self._state: str = "CLOSED"
        self._failure_count: int = 0
        self._last_failure_time: float = 0
        self._half_open_attempts: int = 0
    
    @property
    def state(self) -> str:
        return self._state
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker"""
        if not self._allow_request():
            raise Exception(f"Circuit breaker '{self.name}' is {self._state}")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure(e)
            raise
    
    def _allow_request(self) -> bool:
        """Check if request is allowed"""
        if self._state == "CLOSED":
            return True
        
        if self._state == "OPEN":
            if time.time() - self._last_failure_time > self.recovery_timeout:
                self._state = "HALF_OPEN"
                self._half_open_attempts = 0
                logger.info(f"Circuit breaker '{self.name}' moved to HALF_OPEN")
                return True
            return False
        
        if self._state == "HALF_OPEN":
            if self._half_open_attempts < self.half_open_max_attempts:
                self._half_open_attempts += 1
                return True
            return False
        
        return False
    
    def _on_success(self) -> None:
        """Handle successful request"""
        if self._state == "HALF_OPEN":
            self._state = "CLOSED"
            self._failure_count = 0
            logger.info(f"Circuit breaker '{self.name}' moved to CLOSED")
        
        self._failure_count = 0
    
    def _on_failure(self, error: Exception) -> None:
        """Handle failed request"""
        self._failure_count += 1
        self._last_failure_time = time.time()
        
        if self._state == "CLOSED" and self._failure_count >= self.failure_threshold:
            self._state = "OPEN"
            logger.warning(
                f"Circuit breaker '{self.name}' moved to OPEN "
                f"(failures: {self._failure_count}/{self.failure_threshold})"
            )
        
        if self._state == "HALF_OPEN":
            self._state = "OPEN"
            self._last_failure_time = time.time()
            logger.warning(f"Circuit breaker '{self.name}' moved to OPEN (half-open failed)")
    
    def reset(self) -> None:
        """Reset circuit breaker to CLOSED state"""
        self._state = "CLOSED"
        self._failure_count = 0
        self._last_failure_time = 0
        self._half_open_attempts = 0
        logger.info(f"Circuit breaker '{self.name}' reset to CLOSED")
    
    def get_status(self) -> Dict[str, Any]:
        """Get circuit breaker status"""
        return {
            "name": self.name,
            "state": self._state,
            "failure_count": self._failure_count,
            "failure_threshold": self.failure_threshold,
            "recovery_timeout": self.recovery_timeout,
        }
