"""Chat Domain Events"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class DomainEvent:
    event_type: str
    timestamp: datetime
    data: Any


@dataclass
class ChatCreated(DomainEvent):
    def __init__(self, session_id: str, user_id: str):
        super().__init__(
            event_type="chat.created",
            timestamp=datetime.now(),
            data={"session_id": session_id, "user_id": user_id}
        )


@dataclass
class MessageSent(DomainEvent):
    def __init__(self, session_id: str, message_id: str, content: str):
        super().__init__(
            event_type="message.sent",
            timestamp=datetime.now(),
            data={"session_id": session_id, "message_id": message_id, "content": content}
        )


@dataclass
class ChatCompleted(DomainEvent):
    def __init__(self, session_id: str, response: str):
        super().__init__(
            event_type="chat.completed",
            timestamp=datetime.now(),
            data={"session_id": session_id, "response": response}
        )
