"""Agent Domain Entities"""
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class Agent:
    id: str
    name: str
    description: Optional[str]
    tools: List[str]
    status: str
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


@dataclass
class AgentRun:
    id: str
    agent_id: str
    task_id: str
    status: str
    input: Dict[str, Any]
    output: Optional[Dict[str, Any]]
    error: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]


@dataclass
class AgentResult:
    agent_id: str
    status: str  # success, failed, partial
    output: Any
    error: Optional[str]
    execution_time: float
    tokens_used: int
