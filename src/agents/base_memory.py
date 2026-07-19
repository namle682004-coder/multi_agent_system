"""Base Memory - Memory utilities for agents"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List


class BaseMemory(ABC):
    """Base class for agent memory"""
    
    @abstractmethod
    async def store(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store value in memory"""
        pass
    
    @abstractmethod
    async def retrieve(self, key: str) -> Optional[Any]:
        """Retrieve value from memory"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete value from memory"""
        pass
    
    @abstractmethod
    async def clear(self) -> None:
        """Clear all memory"""
        pass
    
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search memory"""
        pass


class SimpleMemory(BaseMemory):
    """Simple in-memory implementation"""
    
    def __init__(self):
        self._store: Dict[str, Any] = {}
    
    async def store(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        self._store[key] = value
    
    async def retrieve(self, key: str) -> Optional[Any]:
        return self._store.get(key)
    
    async def delete(self, key: str) -> bool:
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    async def clear(self) -> None:
        self._store.clear()
    
    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        results = []
        for key, value in self._store.items():
            if query.lower() in str(key).lower() or query.lower() in str(value).lower():
                results.append({"key": key, "value": value})
                if len(results) >= limit:
                    break
        return results
