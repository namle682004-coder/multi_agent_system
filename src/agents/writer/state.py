from __future__ import annotations
"""Writer Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid

@dataclass
class WriterState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    topic: str = ""
    style: str = "formal"
    word_count: int = 500
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    outline: str = ""
    content: str = ""
    citations: List[str] = field(default_factory=list)
    quality_score: float = 0.0
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "topic": self.topic,
            "status": self.status,
            "word_count": self.word_count,
            "quality_score": self.quality_score,
        }
    
    def mark_outlining(self):
        self.status = "outlining"
        self.current_step = "outlining"
        self.start_time = datetime.now()
    
    def mark_writing(self):
        self.status = "writing"
        self.current_step = "writing"
    
    def mark_citing(self):
        self.status = "citing"
        self.current_step = "citing"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
