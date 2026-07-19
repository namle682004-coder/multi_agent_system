"""Cost Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class ICostService(ABC):
    @abstractmethod
    async def check_budget(self, user_id: str, estimated_cost: float) -> bool:
        pass
    
    @abstractmethod
    async def deduct(self, user_id: str, cost: float) -> bool:
        pass
    
    @abstractmethod
    async def get_budget(self, user_id: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def track_cost(self, user_id: str, tokens: Dict, model: str) -> Dict[str, Any]:
        pass
