"""Intent Service - Phân loại intent"""
from typing import Dict, Any
from src.core.interfaces.services.intent import IIntentService
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class IntentService(IIntentService):
    async def classify(self, message: str) -> Dict[str, Any]:
        if "?" in message or "what" in message.lower():
            return {"intent": "question", "confidence": 0.8}
        elif "write" in message.lower() or "create" in message.lower():
            return {"intent": "write", "confidence": 0.7}
        else:
            return {"intent": "general", "confidence": 0.5}
    
    async def get_intent(self, intent_id: str) -> Dict[str, Any]:
        return {"intent_id": intent_id, "name": "general"}
