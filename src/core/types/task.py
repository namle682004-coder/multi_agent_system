"""Task types"""

from dataclasses import dataclass
from typing import Any, Optional, Dict
from datetime import datetime
from enum import Enum
import uuid


class TaskStatus(str, Enum):
    """Task status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class TaskPriority(str, Enum):
    """Task priority"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Task:
    """Task definition"""
    id: str
    type: str
    payload: Dict[str, Any]
    agent: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.NORMAL
    error: Optional[str] = None
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "payload": self.payload,
            "agent": self.agent,
            "status": self.status.value,
            "priority": self.priority.value,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class TaskResult:
    """Task result"""
    task_id: str
    status: str
    output: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    completed_at: datetime = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "output": self.output,
            "error": self.error,
            "metadata": self.metadata or {},
            "completed_at": self.completed_at.isoformat(),
        }
    
    def is_success(self) -> bool:
        return self.status == "success"
    
    def is_failed(self) -> bool:
        return self.status == "failed"
