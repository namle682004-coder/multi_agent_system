"""Base Repository Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, TypeVar, Generic

T = TypeVar('T')

class IBaseRepository(ABC, Generic[T]):
    @abstractmethod
    async def create(self, data: Dict[str, Any]) -> T:
        pass
    
    @abstractmethod
    async def get(self, id: str) -> Optional[T]:
        pass
    
    @abstractmethod
    async def update(self, id: str, data: Dict[str, Any]) -> T:
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        pass
    
    @abstractmethod
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        pass
