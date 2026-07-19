"""RAG Agent Exceptions"""

class RAGError(Exception):
    """Base exception for RAG Agent"""
    pass

class RetrievalError(RAGError):
    """Error when retrieving documents"""
    pass

class RerankError(RAGError):
    """Error when reranking documents"""
    pass

class GenerationError(RAGError):
    """Error when generating answer"""
    pass

class RAGTimeoutError(RAGError):
    """Timeout during processing"""
    pass
