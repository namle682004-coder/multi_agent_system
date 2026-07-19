from __future__ import annotations
"""Ingest Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

@dataclass
class IngestState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    source_type: str = ""
    source: str = ""
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    raw_content: str = ""
    chunks: List[str] = field(default_factory=list)
    embeddings: List[List[float]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    minio_path: Optional[str] = None
    vector_ids: List[str] = field(default_factory=list)
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "source": self.source,
            "status": self.status,
            "chunks": len(self.chunks),
            "tokens_used": self.tokens_used,
        }
    
    def mark_crawling(self):
        self.status = "crawling"
        self.current_step = "crawling"
        self.start_time = datetime.now()
    
    def mark_loading(self):
        self.status = "loading"
        self.current_step = "loading"
    
    def mark_chunking(self):
        self.status = "chunking"
        self.current_step = "chunking"
    
    def mark_embedding(self):
        self.status = "embedding"
        self.current_step = "embedding"
    
    def mark_storing(self):
        self.status = "storing"
        self.current_step = "storing"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
