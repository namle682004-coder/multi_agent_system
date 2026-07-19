"""Ingest Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class SourceType(str, Enum):
    URL = "url"
    FILE = "file"
    TEXT = "text"

class IngestInput(BaseModel):
    source_type: SourceType = Field(..., description="Type of source")
    source: str = Field(..., description="URL, file path, or text content")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    chunk_size: Optional[int] = Field(None, description="Override chunk size")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "source_type": "url",
                "source": "https://example.com/article",
                "metadata": {"category": "technology"}
            }
        }

class IngestOutput(BaseModel):
    source: str
    chunks: int = Field(..., description="Number of chunks created")
    total_tokens: int = 0
    stored_in_minio: bool = False
    minio_path: Optional[str] = None
    stored_in_vector_db: bool = False
    execution_time: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "source": "https://example.com/article",
                "chunks": 15,
                "total_tokens": 1200,
                "stored_in_minio": True,
                "minio_path": "documents/2024/01/article.txt",
                "stored_in_vector_db": True,
                "execution_time": 3.5,
                "metadata": {"category": "technology"}
            }
        }
