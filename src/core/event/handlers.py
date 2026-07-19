from __future__ import annotations
"""Module handlers.py"""
from typing import Dict, List, Callable, Any
import asyncio

class EventHandler:
    """Simple event handler"""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}

    def register_handler(self, event_type: str, handler: Callable) -> None:
        """Register a handler for an event type"""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    async def handle_event(self, event_type: str, data: Any) -> None:
        """Handle an event"""
        if event_type not in self._handlers:
            return
        tasks = [handler(data) for handler in self._handlers[event_type]]
        await asyncio.gather(*tasks)

