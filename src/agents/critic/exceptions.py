"""Critic Agent Exceptions"""

class CriticError(Exception):
    """Base exception for Critic Agent"""
    pass

class ReflectionError(CriticError):
    """Error when reflecting"""
    pass

class ImprovementError(CriticError):
    """Error when suggesting improvements"""
    pass

class ScoreError(CriticError):
    """Error when scoring"""
    pass

class CriticTimeoutError(CriticError):
    """Timeout during critique"""
    pass
