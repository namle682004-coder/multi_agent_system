"""Guardrail Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class GuardrailInput(BaseModel):
    content: str = Field(..., min_length=1, description="Content to check")
    check_pii: Optional[bool] = Field(True)
    check_toxicity: Optional[bool] = Field(True)
    check_injection: Optional[bool] = Field(True)
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Hello, my email is test@example.com",
                "check_pii": True
            }
        }

class GuardrailOutput(BaseModel):
    content: str = Field(..., description="Original content")
    pii_detected: bool = Field(False)
    toxicity_detected: bool = Field(False)
    injection_detected: bool = Field(False)
    pii_types: List[str] = Field(default_factory=list)
    toxicity_types: List[str] = Field(default_factory=list)
    is_safe: bool = Field(True)
    action: str = Field("allow", description="allow, block, flag")
    reason: Optional[str] = None
    tokens_used: int = 0
    execution_time: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Hello, my email is test@example.com",
                "pii_detected": True,
                "pii_types": ["email"],
                "is_safe": False,
                "action": "flag",
                "reason": "PII detected: email",
                "tokens_used": 100,
                "execution_time": 0.5
            }
        }
