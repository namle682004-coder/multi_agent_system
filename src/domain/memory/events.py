"""Memory Domain Events"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class DomainEvent:
    event_type: str
    timestamp: datetime
    data: Any


@dataclass
class MemoryStored(DomainEvent):
    def __init__(self, memory_id: str, key: str):
        super().__init__(
            event_type="memory.stored",
            timestamp=datetime.now(),
            data={"memory_id": memory_id, "key": key}
        )


@dataclass
class MemoryRetrieved(DomainEvent):
    def __init__(self, memory_id: str, key: str):
        super().__init__(
            event_type="memory.retrieved",
            timestamp=datetime.now(),
            data={"memory_id": memory_id, "key": key}
        )


@dataclass
class MemoryDeleted(DomainEvent):
    def __init__(self, memory_id: str, key: str):
        super().__init__(
            event_type="memory.deleted",
            timestamp=datetime.now(),
            data={"memory_id": memory_id, "key": key}
        )
