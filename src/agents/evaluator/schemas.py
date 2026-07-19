"""Evaluator Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class EvaluatorInput(BaseModel):
    content: str = Field(..., min_length=1, description="Content to evaluate")
    query: Optional[str] = Field(None, description="Original query/topic")
    context: Optional[str] = Field(None, description="Context for accuracy check")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "AI is transforming education...",
                "query": "Impact of AI in education",
                "context": "AI in education research"
            }
        }

class EvaluationScore(BaseModel):
    relevance: float = Field(..., ge=0.0, le=1.0)
    coherence: float = Field(..., ge=0.0, le=1.0)
    accuracy: float = Field(..., ge=0.0, le=1.0)
    overall: float = Field(..., ge=0.0, le=1.0)

class EvaluatorOutput(BaseModel):
    content: str = Field(..., description="Original content")
    scores: EvaluationScore
    feedback: List[str] = Field(default_factory=list)
    issues: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    tokens_used: int = 0
    execution_time: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "AI is transforming education...",
                "scores": {
                    "relevance": 0.85,
                    "coherence": 0.90,
                    "accuracy": 0.80,
                    "overall": 0.85
                },
                "feedback": ["Good relevance", "Clear structure"],
                "issues": ["Missing citation"],
                "recommendations": ["Add more examples"],
                "tokens_used": 300,
                "execution_time": 2.0
            }
        }
