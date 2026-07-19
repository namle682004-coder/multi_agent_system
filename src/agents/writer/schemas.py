"""Writer Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class WriterInput(BaseModel):
    topic: str = Field(..., min_length=1, description="Topic to write about")
    style: Optional[str] = Field("formal", description="Writing style")
    word_count: Optional[int] = Field(500, ge=100, le=5000, description="Target word count")
    outline: Optional[str] = Field(None, description="Pre-defined outline")
    sources: Optional[List[str]] = Field(default_factory=list, description="Sources to cite")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Tác động của AI trong giáo dục",
                "style": "formal",
                "word_count": 500
            }
        }

class WriterOutput(BaseModel):
    title: str = Field(..., description="Article title")
    content: str = Field(..., description="Article content")
    word_count: int = Field(..., description="Actual word count")
    citations: List[str] = Field(default_factory=list)
    quality_score: float = Field(..., ge=0.0, le=1.0)
    tokens_used: int = 0
    execution_time: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "AI trong giáo dục: Cách mạng hay thách thức?",
                "content": "AI đang cách mạng hóa giáo dục...",
                "word_count": 500,
                "citations": ["[1] Smith, J. (2023)"],
                "quality_score": 0.85,
                "tokens_used": 600,
                "execution_time": 3.5
            }
        }
