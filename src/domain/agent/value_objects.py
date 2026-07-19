"""Agent Value Objects"""
from dataclasses import dataclass
from enum import Enum
import uuid


class AgentType(str, Enum):
    RAG = "rag"
    RESEARCH = "research"
    WRITER = "writer"
    EDITOR = "editor"
    EVALUATOR = "evaluator"
    CRITIC = "critic"
    GUARDRAIL = "guardrail"


class AgentStatus(str, Enum):
    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNHEALTHY = "unhealthy"


@dataclass(frozen=True)
class AgentId:
    value: str
    
    @classmethod
    def generate(cls) -> "AgentId":
        return cls(str(uuid.uuid4())[:8])
