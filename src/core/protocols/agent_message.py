from __future__ import annotations
"""Agent Message Protocol"""

from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class MessageType(str, Enum):
    TASK_ASSIGN = "task_assign"
    TASK_RESULT = "task_result"
    TASK_ERROR = "task_error"
    TASK_STATUS = "task_status"
    HEARTBEAT = "heartbeat"
    CANCEL = "cancel"
    CUSTOM = "custom"


class MessageStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class AgentMessage:
    """Message between agents and orchestrator"""
    
    message_id: UUID = field(default_factory=uuid4)
    from_agent: str = ""
    to_agent: str = ""
    task_id: Optional[UUID] = None
    type: MessageType = MessageType.TASK_ASSIGN
    status: MessageStatus = MessageStatus.PENDING
    payload: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            "message_id": str(self.message_id),
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "task_id": str(self.task_id) if self.task_id else None,
            "type": self.type.value,
            "status": self.status.value,
            "payload": self.payload,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "AgentMessage":
        return cls(
            message_id=UUID(data.get("message_id")),
            from_agent=data.get("from_agent", ""),
            to_agent=data.get("to_agent", ""),
            task_id=UUID(data.get("task_id")) if data.get("task_id") else None,
            type=MessageType(data.get("type", "task_assign")),
            status=MessageStatus(data.get("status", "pending")),
            payload=data.get("payload", {}),
            created_at=datetime.fromisoformat(data.get("created_at")),
            updated_at=datetime.fromisoformat(data.get("updated_at")),
        )