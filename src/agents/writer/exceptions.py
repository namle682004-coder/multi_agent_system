"""Writer Agent Exceptions"""

class WriterError(Exception):
    """Base exception for Writer Agent"""
    pass

class ContentError(WriterError):
    """Error when generating content"""
    pass

class OutlineError(WriterError):
    """Error when generating outline"""
    pass

class CitationError(WriterError):
    """Error when adding citations"""
    pass

class WriterTimeoutError(WriterError):
    """Timeout during writing"""
    pass
