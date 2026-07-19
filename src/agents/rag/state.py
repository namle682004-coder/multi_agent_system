from __future__ import annotations
"""RAG Agent State"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

@dataclass
class RAGState:
    """State of RAG Agent during execution"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    query: str = ""
    filter: Optional[Dict] = None
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    documents: List[Dict] = field(default_factory=list)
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
        }
