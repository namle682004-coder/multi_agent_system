"""Vector Provider Interface"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class IVectorProvider(ABC):
    """Interface for vector database providers"""
    
    @abstractmethod
    async def search(self, vector: List[float], limit: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """Search similar vectors"""
        pass
    
    @abstractmethod
    async def insert(self, vector: List[float], payload: Dict[str, Any], **kwargs) -> str:
        """Insert vector with payload"""
        pass
    
    @abstractmethod
    async def delete(self, vector_id: str) -> bool:
        """Delete vector by ID"""
        pass
