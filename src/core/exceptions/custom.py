"""Custom Exceptions"""
from __future__ import annotations

from typing import Any


class AIOSError(Exception):
    """Base exception for the system."""
    
    def __init__(self, message: str = "", code: str = "INTERNAL_ERROR", details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}


class AgentException(AIOSError):
    """Base exception for Agent operations."""
    pass


class NotFoundError(AIOSError):
    """Resource not found"""
    pass


class UnauthorizedError(AIOSError):
    """Unauthorized access"""
    pass


class ForbiddenError(AIOSError):
    """Forbidden access"""
    pass


class ValidationError(AIOSError):
    """Validation error"""
    pass


class RateLimitExceeded(AIOSError):
    """Rate limit exceeded"""
    pass


class QuotaExceeded(AIOSError):
    """Quota exceeded"""
    pass


class ConflictError(AIOSError):
    """Conflict error"""
    pass


class ServiceUnavailableError(AIOSError):
    """Service unavailable"""
    pass


class InvalidAPIKeyError(AIOSError):
    """Invalid API key"""
    pass


class TokenExpiredError(AIOSError):
    """Token expired"""
    pass