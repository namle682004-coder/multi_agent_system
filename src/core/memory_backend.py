"""Memory backend interface"""
from abc import ABC, abstractmethod

class MemoryBackend(ABC):
    @abstractmethod
    async def get(self, key: str):
        pass
    
    @abstractmethod
    async def set(self, key: str, value, ttl: int = None):
        pass
