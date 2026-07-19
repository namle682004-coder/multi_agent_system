"""Memory Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class IMemoryService(ABC):
    @abstractmethod
    async def store(self, key: str, value: Any, ttl: int = 3600) -> None:
        pass
    
    @abstractmethod
    async def retrieve(self, key: str) -> Optional[Any]:
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        pass
    
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list:
        pass
