from __future__ import annotations
"""Guardrail Agent State"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid

@dataclass
class GuardrailState:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    content: str = ""
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    pii_detected: bool = False
    pii_types: List[str] = field(default_factory=list)
    toxicity_detected: bool = False
    toxicity_types: List[str] = field(default_factory=list)
    injection_detected: bool = False
    is_safe: bool = True
    action: str = "allow"
    reason: Optional[str] = None
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "status": self.status,
            "is_safe": self.is_safe,
            "action": self.action,
            "tokens_used": self.tokens_used,
        }
    
    def mark_detecting_pii(self):
        self.status = "detecting_pii"
        self.current_step = "detecting_pii"
        self.start_time = datetime.now()
    
    def mark_detecting_toxicity(self):
        self.status = "detecting_toxicity"
        self.current_step = "detecting_toxicity"
    
    def mark_detecting_injection(self):
        self.status = "detecting_injection"
        self.current_step = "detecting_injection"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
