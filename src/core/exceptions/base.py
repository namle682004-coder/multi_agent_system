"""Base exceptions for core module"""
from typing import Optional

class CoreException(Exception):
    """Base exception for core module"""
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)

class TimeoutException(CoreException):
    """Raised when operation times out"""
    pass

class BudgetException(CoreException):
    """Raised when budget is exceeded"""
    pass
