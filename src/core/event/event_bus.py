from __future__ import annotations
"""Event bus for inter-agent communication"""
from typing import Dict, List, Callable, Any
import asyncio

class EventBus:
    """Simple in-memory event bus"""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscribe to an event"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)

    async def publish(self, event_type: str, data: Any) -> None:
        """Publish an event"""
        if event_type not in self._subscribers:
            return
        tasks = [handler(data) for handler in self._subscribers[event_type]]
        await asyncio.gather(*tasks)
