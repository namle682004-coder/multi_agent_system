"""Chat Value Objects"""
from dataclasses import dataclass
from enum import Enum
import uuid


class ChatStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


@dataclass(frozen=True)
class MessageId:
    value: str
    
    @classmethod
    def generate(cls) -> "MessageId":
        return cls(str(uuid.uuid4())[:8])


@dataclass(frozen=True)
class SessionId:
    value: str
    
    @classmethod
    def generate(cls) -> "SessionId":
        return cls(str(uuid.uuid4())[:8])
