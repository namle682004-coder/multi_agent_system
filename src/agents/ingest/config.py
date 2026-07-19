from __future__ import annotations
"""Ingest Agent Configuration"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class IngestConfig:
    """Configuration for Ingest Agent with MinIO"""
    
    # MinIO Config
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "documents"
    minio_secure: bool = False
    
    # Chunking Config
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Embedding Config
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    
    # Vector DB Config
    vector_collection: str = "documents"
    
    # Processing Config
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    supported_formats: list = None
    
    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = ["pdf", "docx", "txt", "md", "html"]
    
    @classmethod
    def from_dict(cls, data: dict) -> "IngestConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
