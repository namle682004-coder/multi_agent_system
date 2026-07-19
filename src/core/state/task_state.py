from __future__ import annotations
"""Task state management"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Optional
from datetime import datetime

class TaskStatus(str, Enum):
    """Trạng thái của một task"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

@dataclass
class TaskState:
    """State của một task trong quá trình thực thi"""
    
    task_id: str
    run_id: str
    agent_name: str
    status: TaskStatus = TaskStatus.PENDING
    input: dict = field(default_factory=dict)
    output: Any = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "run_id": self.run_id,
            "agent_name": self.agent_name,
            "status": self.status.value,
            "input": self.input,
            "output": self.output,
            "error": self.error,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "metadata": self.metadata,
        }
    
    def is_completed(self) -> bool:
        return self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
    
    def is_running(self) -> bool:
        return self.status == TaskStatus.RUNNING
    
    def can_retry(self) -> bool:
        return self.retry_count < self.max_retries and self.status == TaskStatus.FAILED

