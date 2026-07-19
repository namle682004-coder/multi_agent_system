# src/core/interfaces/services/stream.py
"""Stream Service Interface"""

from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, Any, Optional


class IStreamService(ABC):
    """Interface cho Stream Service"""
    
    @abstractmethod
    async def stream(
        self,
        run_id: str,
        user_id: str,
        format: str = "sse",
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Stream events cho một run
        
        Args:
            run_id: Run ID
            user_id: User ID
            format: Output format (sse, websocket, json)
            
        Yields:
            Dict: Event data
        """
        pass
    
    @abstractmethod
    async def get_status(self, run_id: str) -> Dict[str, Any]:
        """
        Get current status của stream
        
        Args:
            run_id: Run ID
            
        Returns:
            Dict: Status info
        """
        pass
    
    @abstractmethod
    async def close(self, run_id: str) -> None:
        """
        Đóng stream
        
        Args:
            run_id: Run ID
        """
        pass