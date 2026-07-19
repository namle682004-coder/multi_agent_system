"""
Shared exceptions - Base exceptions for the system
"""

class AppException(Exception):
    """Base exception for the application"""
    pass


class ChatError(AppException):
    """Chat related errors"""
    pass


class ValidationError(ChatError):
    """Input validation errors"""
    pass


class RateLimitError(ChatError):
    """Rate limit exceeded"""
    pass


class IdempotencyError(ChatError):
    """Idempotency errors"""
    pass


class GuardrailError(ChatError):
    """Guardrail safety errors"""
    pass


class NotFoundError(ChatError):
    """Resource not found"""
    pass


class ConflictError(ChatError):
    """Resource conflict"""
    pass


class DatabaseError(ChatError):
    """Database errors"""
    pass


class ConfigurationError(ChatError):
    """Configuration errors"""
    pass


class AgentError(ChatError):
    """Agent execution errors"""
    pass


class OrchestratorError(ChatError):
    """Orchestrator errors"""
    pass
