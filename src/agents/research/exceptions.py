"""Research Agent Exceptions"""

class ResearchError(Exception):
    """Base exception for Research Agent"""
    pass

class SearchError(ResearchError):
    """Error when searching"""
    pass

class CrawlError(ResearchError):
    """Error when crawling"""
    pass

class SynthesisError(ResearchError):
    """Error when synthesizing"""
    pass

class ResearchTimeoutError(ResearchError):
    """Timeout during research"""
    pass

class ResearchValidationError(ResearchError):
    """Validation error"""
    pass
