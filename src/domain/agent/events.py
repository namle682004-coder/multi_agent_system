"""Agent Domain Events"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class DomainEvent:
    event_type: str
    timestamp: datetime
    data: Any


@dataclass
class AgentRegistered(DomainEvent):
    def __init__(self, agent_id: str, name: str):
        super().__init__(
            event_type="agent.registered",
            timestamp=datetime.now(),
            data={"agent_id": agent_id, "name": name}
        )


@dataclass
class AgentStarted(DomainEvent):
    def __init__(self, agent_id: str, task_id: str):
        super().__init__(
            event_type="agent.started",
            timestamp=datetime.now(),
            data={"agent_id": agent_id, "task_id": task_id}
        )


@dataclass
class AgentCompleted(DomainEvent):
    def __init__(self, agent_id: str, task_id: str, status: str):
        super().__init__(
            event_type="agent.completed",
            timestamp=datetime.now(),
            data={"agent_id": agent_id, "task_id": task_id, "status": status}
        )
