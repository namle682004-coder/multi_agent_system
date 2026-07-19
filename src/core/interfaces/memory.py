"""
Memory Interface - Định nghĩa interface cho memory backend
"""

from abc import ABC, abstractmethod
from typing import Any, Optional, List, Dict


class IMemoryBackend(ABC):
    """Interface cho memory backend"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Lấy value từ memory"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Lưu value vào memory"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Xóa key khỏi memory"""
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Kiểm tra key tồn tại"""
        pass
    
    @abstractmethod
    async def clear(self) -> None:
        """Xóa tất cả memory"""
        pass
    
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Tìm kiếm trong memory"""
        pass
