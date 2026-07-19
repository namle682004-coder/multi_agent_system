"""
Base Agent - Abstract base class for all AI agents

All agents in the system inherit from this class.
Provides common functionality and interface.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all AI agents"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = self.__class__.__name__.lower().replace("agent", "")
        logger.info(f"Agent initialized: {self.name}")
    
    @abstractmethod
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent logic"""
        pass
    
    def get_name(self) -> str:
        return self.name
    
    def get_config(self) -> Dict[str, Any]:
        return self.config
