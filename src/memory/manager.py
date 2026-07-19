from __future__ import annotations
"""Memory Manager - Orchestrates memory backends"""
from typing import Optional, Any, List
from src.core.interfaces.memory import IMemoryBackend

class MemoryManager:
    """Memory manager - orchestrates short/long/vector memory"""
    
    def __init__(self):
        self.short_term = None
        self.long_term = None
        self.vector = None
    
    def register_backend(self, name: str, backend: IMemoryBackend):
        setattr(self, name, backend)
    
    async def store(self, key: str, value: Any, ttl: Optional[int] = None):
        if self.short_term:
            await self.short_term.set(key, value, ttl)
    
    async def retrieve(self, key: str) -> Optional[Any]:
        if self.short_term:
            return await self.short_term.get(key)
        return None
    
    async def search(self, query: str, limit: int = 10) -> List[dict]:
        if self.vector:
            return await self.vector.search(query, limit)
        return []
