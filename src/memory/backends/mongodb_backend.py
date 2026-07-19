"""
MongoDB Backend - Memory storage backend
"""

from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class MongoDBBackend:
    """MongoDB backend for memory storage"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._store: Dict[str, Dict] = {}
        logger.info("MongoDBBackend initialized (in-memory fallback)")
    
    async def get(self, key: str) -> Optional[Any]:
        return self._store.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = None) -> None:
        self._store[key] = {"value": value, "ttl": ttl}
    
    async def delete(self, key: str) -> bool:
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    async def exists(self, key: str) -> bool:
        return key in self._store
