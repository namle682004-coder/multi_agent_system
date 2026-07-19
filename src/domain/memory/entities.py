"""Memory Domain Entities"""
from dataclasses import dataclass
from typing import Optional, Any, Dict, List
from datetime import datetime


@dataclass
class Memory:
    id: str
    key: str
    value: Any
    type: str  # short, long, vector
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    ttl: Optional[int]


@dataclass
class MemoryEntry:
    id: str
    memory_id: str
    content: str
    embedding: Optional[List[float]]
    score: float
    metadata: Dict[str, Any]


@dataclass
class MemorySearch:
    id: str
    query: str
    results: List[MemoryEntry]
    total: int
    execution_time: float
