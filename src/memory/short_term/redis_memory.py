"""
Redis Memory - Short-term memory with Redis backend
"""

import json
from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RedisMemory:
    """Short-term memory using Redis"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._cache: Dict[str, Any] = {}
        logger.info("RedisMemory initialized (in-memory fallback)")
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from memory"""
        return self._cache.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Set value in memory"""
        self._cache[key] = value
    
    async def delete(self, key: str) -> None:
        """Delete value from memory"""
        if key in self._cache:
            del self._cache[key]
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        return key in self._cache
    
    async def clear(self) -> None:
        """Clear all memory"""
        self._cache.clear()


class ShortTermMemory:
    """Short-term memory wrapper"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.redis = RedisMemory(config)
    
    async def get(self, key: str) -> Optional[Any]:
        return await self.redis.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        await self.redis.set(key, value, ttl)
    
    async def delete(self, key: str) -> None:
        await self.redis.delete(key)
    
    async def clear(self) -> None:
        await self.redis.clear()
