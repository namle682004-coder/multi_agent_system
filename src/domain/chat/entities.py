"""Chat Domain Entities"""
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


@dataclass
class Message:
    id: str
    content: str
    role: str  # user, assistant, system
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class Session:
    id: str
    user_id: str
    status: str  # active, archived, deleted
    messages: List[Message]
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any]


@dataclass
class Chat:
    id: str
    session_id: str
    user_id: str
    message: str
    response: str
    intent: str
    confidence: float
    created_at: datetime
