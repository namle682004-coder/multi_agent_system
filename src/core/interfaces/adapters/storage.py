"""Storage Provider Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class IStorageProvider(ABC):
    """Interface for storage providers"""
    
    @abstractmethod
    async def upload(self, content: bytes, filename: str, **kwargs) -> Dict[str, Any]:
        """Upload file"""
        pass
    
    @abstractmethod
    async def download(self, path: str) -> Optional[bytes]:
        """Download file"""
        pass
    
    @abstractmethod
    async def delete(self, path: str) -> bool:
        """Delete file"""
        pass
