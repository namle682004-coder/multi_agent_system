"""
Base Worker - Abstract class for all workers
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class BaseWorker(ABC):
    """Base class for all workers"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = self.__class__.__name__.lower().replace("worker", "")
        self.is_running = False
        logger.info(f"Worker initialized: {self.name}")
    
    @abstractmethod
    async def start(self) -> None:
        """Start the worker"""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the worker"""
        pass
    
    async def health_check(self) -> Dict[str, Any]:
        """Check worker health"""
        return {
            "name": self.name,
            "is_running": self.is_running,
            "status": "healthy" if self.is_running else "stopped"
        }
