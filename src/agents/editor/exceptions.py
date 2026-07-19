"""Editor Agent Exceptions"""

class EditorError(Exception):
    """Base exception for Editor Agent"""
    pass

class GrammarError(EditorError):
    """Error when checking grammar"""
    pass

class StyleError(EditorError):
    """Error when improving style"""
    pass

class StructureError(EditorError):
    """Error when fixing structure"""
    pass

class EditorTimeoutError(EditorError):
    """Timeout during editing"""
    pass
