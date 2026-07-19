"""Task schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class TaskStatus(str, Enum):
    """Task status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

class Task(BaseModel):
    """Task model"""
    id: str = Field(..., description="Task ID")
    run_id: str = Field(..., description="Run ID")
    agent: str = Field(..., description="Agent name")
    type: str = Field(..., description="Task type")
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Optional[Any] = None
    error: Optional[str] = None
    priority: int = Field(0, ge=0, description="Priority (higher = more important)")
    retry_count: int = Field(0, ge=0)
    max_retries: int = Field(3, ge=0)
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TaskResult(BaseModel):
    """Task result model"""
    task_id: str = Field(..., description="Task ID")
    status: TaskStatus = Field(..., description="Task status")
    output: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    tokens_used: int = Field(0, ge=0)
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
