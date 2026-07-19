"""Evaluator Agent Exceptions"""

class EvaluatorError(Exception):
    """Base exception for Evaluator Agent"""
    pass

class ScoreError(EvaluatorError):
    """Error when calculating scores"""
    pass

class AnalysisError(EvaluatorError):
    """Error when analyzing content"""
    pass

class EvaluatorTimeoutError(EvaluatorError):
    """Timeout during evaluation"""
    pass
