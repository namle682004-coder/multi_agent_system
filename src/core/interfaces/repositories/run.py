"""Run Repository Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List


class IRunRepository(ABC):
    """Interface for Run Repository"""
    
    @abstractmethod
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new run"""
        pass
    
    @abstractmethod
    async def get(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get run by ID"""
        pass
    
    @abstractmethod
    async def update(self, run_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update run"""
        pass
    
    @abstractmethod
    async def delete(self, run_id: str) -> bool:
        """Delete run"""
        pass
    
    @abstractmethod
    async def soft_delete(self, run_id: str) -> bool:
        """Soft delete run"""
        pass
    
    @abstractmethod
    async def list(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "-created_at",
    ) -> tuple:
        """List runs with filters"""
        pass
