"""Research Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class ResearchInput(BaseModel):
    """Input schema for Research Agent"""
    query: str = Field(..., description="Research question", min_length=1)
    max_results: Optional[int] = Field(5, ge=1, le=20, description="Max search results")
    sources: Optional[List[str]] = Field(default=["web", "academic"], description="Sources to search")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "AI trong giáo dục là gì?",
                "max_results": 5,
                "sources": ["web", "academic"]
            }
        }

class ResearchOutput(BaseModel):
    """Output schema for Research Agent"""
    answer: str = Field(..., description="Research answer")
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    tokens_used: int = 0
    execution_time: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "AI đang cách mạng hóa giáo dục...",
                "sources": [{"title": "AI in Education", "url": "https://..."}],
                "confidence": 0.85,
                "tokens_used": 500,
                "execution_time": 2.5
            }
        }
