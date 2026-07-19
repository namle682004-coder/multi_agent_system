"""Critic Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class CriticInput(BaseModel):
    content: str = Field(..., min_length=1, description="Content to critique")
    context: Optional[str] = Field(None, description="Context for reflection")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "AI is transforming education...",
                "context": "AI in education research paper"
            }
        }

class CriticOutput(BaseModel):
    content: str = Field(..., description="Original content")
    reflection: str = Field(..., description="Reflection analysis")
    issues: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    score: float = Field(..., ge=0.0, le=1.0)
    approved: bool = Field(False, description="Whether content is approved")
    revision_needed: bool = Field(False, description="Whether revision is needed")
    tokens_used: int = 0
    execution_time: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "AI is transforming education...",
                "reflection": "Content is good but needs more examples",
                "issues": ["Missing examples", "Lack of citations"],
                "improvements": ["Add case studies", "Include citations"],
                "score": 0.82,
                "approved": True,
                "revision_needed": False,
                "tokens_used": 300,
                "execution_time": 1.8
            }
        }
