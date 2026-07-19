"""Human Loop models"""
from pydantic import BaseModel
from typing import Optional

class ApprovalRequest(BaseModel):
    content: str
    context: dict
    timeout: int = 300

class ApprovalResult(BaseModel):
    approved: bool
    reason: Optional[str] = None
    feedback: Optional[str] = None
