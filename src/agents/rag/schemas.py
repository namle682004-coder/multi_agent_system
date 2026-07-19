"""RAG Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class RAGInput(BaseModel):
    """Input schema for RAG Agent"""
    query: str = Field(..., description="Question to answer", min_length=1)
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of documents")
    filter: Optional[Dict[str, Any]] = Field(default_factory=dict)
    session_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "AI trong giáo dục là gì?",
                "top_k": 5
            }
        }

class RAGOutput(BaseModel):
    """Output schema for RAG Agent"""
    answer: str = Field(..., description="Answer")
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)
    tokens_used: int = 0
    execution_time: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
