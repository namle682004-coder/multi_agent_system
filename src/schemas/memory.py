"""Memory schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from datetime import datetime

class MemoryEntry(BaseModel):
    """Memory entry model"""
    id: str = Field(..., description="Memory ID")
    key: str = Field(..., description="Memory key")
    value: Any = Field(..., description="Memory value")
    type: str = Field(..., description="short, long, vector")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    ttl: Optional[int] = Field(None, description="Time to live in seconds")
    
    class Config:
        from_attributes = True

class MemorySearchResult(BaseModel):
    """Memory search result"""
    entries: List[MemoryEntry] = Field(default_factory=list)
    total: int = Field(0, ge=0)
    query: str = Field(..., description="Search query")
    execution_time: float = Field(0.0, ge=0.0)
    
    class Config:
        from_attributes = True
