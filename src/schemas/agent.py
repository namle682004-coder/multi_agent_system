"""Agent schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class AgentStatus(str, Enum):
    """Agent status"""
    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNHEALTHY = "unhealthy"

class AgentDTO(BaseModel):
    """Agent data transfer object"""
    id: str = Field(..., description="Agent ID")
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = Field(None, max_length=500)
    tools: List[str] = Field(default_factory=list)
    status: AgentStatus = Field(default=AgentStatus.REGISTERED)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Update timestamp")
    
    class Config:
        from_attributes = True

class AgentResult(BaseModel):
    """Agent execution result"""
    status: str = Field(..., description="success, failed, partial")
    output: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    tokens_used: int = Field(0, ge=0)
    
    class Config:
        from_attributes = True
