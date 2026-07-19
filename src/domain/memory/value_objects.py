"""Memory Value Objects"""
from dataclasses import dataclass
from enum import Enum
import uuid


class MemoryType(str, Enum):
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    VECTOR = "vector"


@dataclass(frozen=True)
class MemoryId:
    value: str
    
    @classmethod
    def generate(cls) -> "MemoryId":
        return cls(str(uuid.uuid4())[:8])
