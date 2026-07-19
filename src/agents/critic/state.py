from __future__ import annotations
"""Critic Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid

@dataclass
class CriticState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    content: str = ""
    context: str = ""
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    reflection: str = ""
    issues: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)
    score: float = 0.0
    approved: bool = False
    revision_needed: bool = False
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "status": self.status,
            "score": self.score,
            "approved": self.approved,
            "revision_needed": self.revision_needed,
            "tokens_used": self.tokens_used,
        }
    
    def mark_reflecting(self):
        self.status = "reflecting"
        self.current_step = "reflecting"
        self.start_time = datetime.now()
    
    def mark_improving(self):
        self.status = "improving"
        self.current_step = "improving"
    
    def mark_scoring(self):
        self.status = "scoring"
        self.current_step = "scoring"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
