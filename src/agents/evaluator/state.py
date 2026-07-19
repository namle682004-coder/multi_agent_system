from __future__ import annotations
"""Evaluator Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid

@dataclass
class EvaluatorState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    content: str = ""
    query: str = ""
    context: str = ""
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    relevance_score: float = 0.0
    coherence_score: float = 0.0
    accuracy_score: float = 0.0
    overall_score: float = 0.0
    feedback: List[str] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "status": self.status,
            "overall_score": self.overall_score,
            "tokens_used": self.tokens_used,
        }
    
    def mark_evaluating_relevance(self):
        self.status = "evaluating_relevance"
        self.current_step = "evaluating_relevance"
        self.start_time = datetime.now()
    
    def mark_evaluating_coherence(self):
        self.status = "evaluating_coherence"
        self.current_step = "evaluating_coherence"
    
    def mark_evaluating_accuracy(self):
        self.status = "evaluating_accuracy"
        self.current_step = "evaluating_accuracy"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
