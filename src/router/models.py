"""Router models"""
from pydantic import BaseModel
from typing import Dict, Any, Optional


class IntentResult(BaseModel):
    """Intent classification result"""
    intent: str
    confidence: float
    entities: Dict[str, Any] = {}
    raw_scores: Optional[Dict[str, float]] = None
