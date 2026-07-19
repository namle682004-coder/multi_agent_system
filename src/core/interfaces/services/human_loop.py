"""Human Loop Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class IHumanLoopService(ABC):
    @abstractmethod
    async def request_approval(self, content: str, context: Dict) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def get_status(self, approval_id: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def resolve(self, approval_id: str, approved: bool, feedback: Optional[str] = None) -> Dict[str, Any]:
        pass
