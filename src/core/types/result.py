"""Result types"""

from dataclasses import dataclass, field
from typing import Any, Optional, Dict, List
from datetime import datetime
from enum import Enum


class ResultStatus(str, Enum):
    """Result status"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"
    PENDING = "pending"


@dataclass
class AgentResult:
    """Agent execution result"""
    agent_name: str
    status: ResultStatus
    output: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    execution_time: float = 0.0
    tokens_used: int = 0
    
    def to_dict(self) -> dict:
        return {
            "agent_name": self.agent_name,
            "status": self.status.value,
            "output": self.output,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time": self.execution_time,
            "tokens_used": self.tokens_used,
        }
    
    def is_success(self) -> bool:
        return self.status == ResultStatus.SUCCESS


@dataclass
class AggregatedResult:
    """Aggregated result from multiple agents"""
    status: ResultStatus
    results: List[AgentResult] = field(default_factory=list)
    final_output: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    total_execution_time: float = 0.0
    total_tokens: int = 0
    
    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "results": [r.to_dict() for r in self.results],
            "final_output": self.final_output,
            "error": self.error,
            "metadata": self.metadata,
            "total_execution_time": self.total_execution_time,
            "total_tokens": self.total_tokens,
        }


@dataclass
class Result:
    """Generic result"""
    status: str
    data: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    created_at: datetime = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata or {},
            "created_at": self.created_at.isoformat(),
        }
    
    def is_success(self) -> bool:
        return self.status == "success"
    
    def is_error(self) -> bool:
        return self.status == "error"
