"""Guardrail Agent Exceptions"""

class GuardrailError(Exception):
    """Base exception for Guardrail Agent"""
    pass

class PIIError(GuardrailError):
    """PII detected"""
    pass

class ToxicityError(GuardrailError):
    """Toxicity detected"""
    pass

class InjectionError(GuardrailError):
    """Prompt injection detected"""
    pass

class GuardrailTimeoutError(GuardrailError):
    """Timeout during check"""
    pass
