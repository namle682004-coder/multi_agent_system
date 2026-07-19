"""Base Repository"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, TypeVar, Generic

T = TypeVar('T')


class BaseRepository(ABC, Generic[T]):
    """Base repository with CRUD operations"""
    
    def __init__(self, collection_name: str = None):
        """Initialize repository with optional collection name"""
        self.collection_name = collection_name
    
    @abstractmethod
    async def create(self, data: Dict[str, Any]) -> T:
        """Create a new record"""
        pass
    
    @abstractmethod
    async def get(self, id: str) -> Optional[T]:
        """Get record by ID"""
        pass
    
    @abstractmethod
    async def update(self, id: str, data: Dict[str, Any]) -> T:
        """Update record"""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        """Delete record"""
        pass
    
    @abstractmethod
    async def list(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "-created_at",
    ) -> tuple:
        """List records with filters"""
        pass
