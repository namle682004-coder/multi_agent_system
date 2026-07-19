"""Ingest Agent Exceptions"""

class IngestError(Exception):
    """Base exception for Ingest Agent"""
    pass

class CrawlError(IngestError):
    """Error when crawling web"""
    pass

class LoadError(IngestError):
    """Error when loading file"""
    pass

class ChunkError(IngestError):
    """Error when chunking text"""
    pass

class EmbeddingError(IngestError):
    """Error when generating embeddings"""
    pass

class StorageError(IngestError):
    """Error when storing (MinIO or Vector DB)"""
    pass

class IngestTimeoutError(IngestError):
    """Timeout during ingestion"""
    pass
