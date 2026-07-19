# src/schemas/run.py
"""
Run schemas - Quản lý run lifecycle
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime


class RunStatus(str, Enum):
    """Trạng thái của một run"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"
    WAITING_APPROVAL = "waiting_approval"


class RunPriority(str, Enum):
    """Độ ưu tiên của run"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class RunCreate(BaseModel):
    """Tạo mới run"""
    user_id: str = Field(..., min_length=1)
    session_id: Optional[str] = None
    intent: str = Field(..., min_length=1)
    input_message: str = Field(..., min_length=1)
    context: Dict[str, Any] = Field(default_factory=dict)
    priority: RunPriority = Field(default=RunPriority.NORMAL)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RunUpdate(BaseModel):
    """Cập nhật run"""
    status: Optional[RunStatus] = None
    output: Optional[str] = None
    error: Optional[str] = None
    tokens_used: Optional[int] = None
    cost: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class RunResponse(BaseModel):
    """Response run"""
    run_id: str
    user_id: str
    session_id: Optional[str]
    intent: str
    input_message: str
    output: Optional[str]
    status: RunStatus
    priority: RunPriority
    tokens_used: int
    cost: float
    execution_time: float
    error: Optional[str]
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class RunListResponse(BaseModel):
    """Danh sách runs"""
    items: List[RunResponse]
    total: int
    limit: int
    offset: int


class RunStatusResponse(BaseModel):
    """Trạng thái run"""
    run_id: str
    status: RunStatus
    progress: float = Field(ge=0.0, le=1.0, description="Progress 0-1")
    current_step: Optional[str]
    started_at: datetime
    updated_at: datetime
    estimated_completion: Optional[datetime]