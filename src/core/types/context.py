"""Context types"""

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class ExecutionContext:
    """Execution context"""
    trace_id: str
    user_id: str
    session_id: Optional[str] = None
    variables: Dict[str, Any] = None
    
    def to_dict(self) -> dict:
        return {
            "trace_id": self.trace_id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "variables": self.variables or {},
        }
