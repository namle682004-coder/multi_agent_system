"""Run Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class IRunService(ABC):
    @abstractmethod
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def get(self, run_id: str) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    async def update(self, run_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        pass
    
    @abstractmethod
    async def delete(self, run_id: str) -> bool:
        pass
