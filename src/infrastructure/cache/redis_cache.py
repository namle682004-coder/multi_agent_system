"""Redis Cache"""
import json
from typing import Optional, Any, Dict, List
import redis.asyncio as redis
from src.config.settings import settings
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RedisCache:
    """Redis cache client"""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def connect(self) -> None:
        if self._client is not None:
            return
        try:
            self._client = await redis.from_url(
                settings.REDIS_URL,
                decode_responses=True
            )
            logger.info("Redis connected")
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            raise
    
    async def get(self, key: str) -> Optional[Any]:
        if not self._client:
            await self.connect()
        value = await self._client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        if not self._client:
            await self.connect()
        serialized = json.dumps(value) if not isinstance(value, str) else value
        await self._client.setex(key, ttl, serialized)
    
    async def delete(self, key: str) -> None:
        if not self._client:
            await self.connect()
        await self._client.delete(key)
    
    async def exists(self, key: str) -> bool:
        if not self._client:
            await self.connect()
        return await self._client.exists(key) > 0
    
    async def clear(self) -> None:
        if not self._client:
            await self.connect()
        await self._client.flushdb()
    
    async def keys(self, pattern: str = "*") -> List[str]:
        if not self._client:
            await self.connect()
        return await self._client.keys(pattern)
