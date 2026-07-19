from __future__ import annotations
"""Research Agent State"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
import uuid

@dataclass
class ResearchState:
    """State of Research Agent during execution"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    query: str = ""
    sources: List[str] = field(default_factory=list)
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    findings: List[Dict] = field(default_factory=list)
    search_results: List[Dict] = field(default_factory=list)
    crawled_data: List[Dict] = field(default_factory=list)
    answer: str = ""
    confidence: float = 0.0
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "query": self.query,
            "status": self.status,
            "answer": self.answer,
            "confidence": self.confidence,
            "tokens_used": self.tokens_used,
            "sources": self.sources[:5]
        }
    
    def mark_searching(self):
        self.status = "searching"
        self.current_step = "searching"
        self.start_time = datetime.now()
    
    def mark_crawling(self):
        self.status = "crawling"
        self.current_step = "crawling"
    
    def mark_synthesizing(self):
        self.status = "synthesizing"
        self.current_step = "synthesizing"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
