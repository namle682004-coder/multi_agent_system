from __future__ import annotations
"""Type definitions for orchestrator"""

from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class TaskType(str, Enum):
    SINGLE = "single"
    PARALLEL = "parallel"
    SEQUENTIAL = "sequential"
    DEPENDENT = "dependent"


@dataclass
class Task:
    """Task definition"""
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    description: str = ""
    agent_type: str = ""
    dependencies: List[UUID] = field(default_factory=list)
    params: Dict[str, Any] = field(default_factory=dict)
    priority: str = "medium"
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    
    def is_ready(self, completed: List[UUID]) -> bool:
        return all(dep in completed for dep in self.dependencies)
    
    def to_dict(self) -> Dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "agent_type": self.agent_type,
            "status": self.status.value,
            "dependencies": [str(d) for d in self.dependencies],
            "error": self.error,
        }


@dataclass
class ExecutionPlan:
    """Execution plan for a task"""
    id: UUID = field(default_factory=uuid4)
    tasks: List[Task] = field(default_factory=list)
    execution_mode: str = "sequential"
    total_estimated_tokens: int = 0
    total_estimated_cost: float = 0.0
    estimated_duration_seconds: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ExecutionResult:
    """Result of task execution"""
    task_id: UUID
    success: bool
    output: Any = None
    error: Optional[str] = None
    tokens_used: int = 0
    cost_usd: float = 0.0
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)