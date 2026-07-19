"""Memory models"""
from pydantic import BaseModel
from typing import Any, Optional

class MemoryEntry(BaseModel):
    key: str
    value: Any
    ttl: Optional[int] = 3600
    created_at: str
