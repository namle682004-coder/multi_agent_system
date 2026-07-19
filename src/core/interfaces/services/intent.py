"""Intent Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any

class IIntentService(ABC):
    @abstractmethod
    async def classify(self, message: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def get_intent(self, intent_id: str) -> Dict[str, Any]:
        pass
