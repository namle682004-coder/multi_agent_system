"""Memory Service - Quản lý memory"""
from typing import Dict, Any, Optional
from src.core.interfaces.services.memory import IMemoryService
from src.infrastructure.repositories.memory_repo import MemoryRepository
from src.core.interfaces.repositories.base import IBaseRepository
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class MemoryService(IMemoryService):
    def __init__(self, repository: IBaseRepository):
        self.repository = repository
    
    async def store(self, key: str, value: Any, ttl: int = 3600) -> None:
        await self.repository.create({
            "key": key,
            "value": value,
            "ttl": ttl
        })
    
    async def retrieve(self, key: str) -> Optional[Any]:
        result = await self.repository.get(key)
        return result.get("value") if result else None
    
    async def delete(self, key: str) -> bool:
        return await self.repository.delete(key)
    
    async def search(self, query: str, limit: int = 10) -> list:
        results, _ = await self.repository.list({"query": query}, limit, 0)
        return results
