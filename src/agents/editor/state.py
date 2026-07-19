from __future__ import annotations
"""Editor Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid

@dataclass
class EditorState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    content: str = ""
    style: str = "formal"
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    grammar_fixed: str = ""
    style_improved: str = ""
    structure_fixed: str = ""
    final_content: str = ""
    changes: List[str] = field(default_factory=list)
    grammar_issues: List[str] = field(default_factory=list)
    style_improvements: List[str] = field(default_factory=list)
    quality_score: float = 0.0
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "status": self.status,
            "quality_score": self.quality_score,
            "tokens_used": self.tokens_used,
        }
    
    def mark_grammar_checking(self):
        self.status = "grammar_checking"
        self.current_step = "grammar_checking"
        self.start_time = datetime.now()
    
    def mark_style_improving(self):
        self.status = "style_improving"
        self.current_step = "style_improving"
    
    def mark_structure_fixing(self):
        self.status = "structure_fixing"
        self.current_step = "structure_fixing"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
