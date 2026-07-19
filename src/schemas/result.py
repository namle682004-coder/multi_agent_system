"""Result schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from enum import Enum

class ResultStatus(str, Enum):
    """Result status"""
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    PENDING = "pending"

class Result(BaseModel):
    """Generic result wrapper"""
    status: ResultStatus = Field(..., description="Result status")
    data: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    
    class Config:
        from_attributes = True
    
    def is_success(self) -> bool:
        return self.status == ResultStatus.SUCCESS
    
    def is_failed(self) -> bool:
        return self.status == ResultStatus.FAILED
    
    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time": self.execution_time,
        }
