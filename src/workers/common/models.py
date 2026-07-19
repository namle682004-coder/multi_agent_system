"""Common data models for worker components."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class WorkerTaskResult:
    """Simple result container shared across worker modules."""

    task_id: str
    status: str = "success"
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {"task_id": self.task_id, "status": self.status, "data": self.data, "metadata": self.metadata}


@dataclass
class DeadLetterRecord:
    """Record stored when a task reaches the dead-letter queue."""

    task_id: str
    user_id: str
    agent_type: str
    query: str
    config: Dict[str, Any]
    retry_count: int
    previous_failure: Optional[str]
    submitted_at: Optional[str]
    moved_to_dlq_at: str
    status: str = "pending_review"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "user_id": self.user_id,
            "agent_type": self.agent_type,
            "query": self.query,
            "config": self.config,
            "retry_count": self.retry_count,
            "previous_failure": self.previous_failure,
            "submitted_at": self.submitted_at,
            "moved_to_dlq_at": self.moved_to_dlq_at,
            "status": self.status,
        }
