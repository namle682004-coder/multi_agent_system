"""Search Provider Interface"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class ISearchProvider(ABC):
    """Interface for search providers"""
    
    @abstractmethod
    async def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        """Search for information"""
        pass
