"""
Message Bus Interface - Định nghĩa interface cho message bus
"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Optional


class IMessageBus(ABC):
    """Interface cho message bus"""
    
    @abstractmethod
    async def publish(self, channel: str, message: Any) -> None:
        """Publish message to channel"""
        pass
    
    @abstractmethod
    async def subscribe(self, channel: str, handler: Callable) -> None:
        """Subscribe to channel"""
        pass
    
    @abstractmethod
    async def unsubscribe(self, channel: str, handler: Callable) -> None:
        """Unsubscribe from channel"""
        pass
