"""Stream models"""
from pydantic import BaseModel
from typing import Any, Dict

class StreamEvent(BaseModel):
    type: str  # start, progress, done, error
    data: Any
    metadata: Dict[str, Any] = {}
