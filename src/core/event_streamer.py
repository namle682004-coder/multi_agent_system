"""
Event Streamer - Stream events to clients (SSE/WebSocket)
"""

import json
import asyncio
from typing import Dict, Any, Optional, AsyncGenerator, List
from datetime import datetime
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class EventStreamer:
    """Stream events to clients via SSE or WebSocket"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}
        self._lock = asyncio.Lock()
        self._run_id: Optional[str] = None
    
    def set_run_id(self, run_id: str) -> None:
        """Set current run ID"""
        self._run_id = run_id
    
    async def subscribe(self, run_id: str) -> asyncio.Queue:
        """Subscribe to events for a run"""
        async with self._lock:
            if run_id not in self._subscribers:
                self._subscribers[run_id] = []
            queue = asyncio.Queue()
            self._subscribers[run_id].append(queue)
            return queue
    
    async def unsubscribe(self, run_id: str, queue: asyncio.Queue) -> None:
        """Unsubscribe from events"""
        async with self._lock:
            if run_id in self._subscribers:
                if queue in self._subscribers[run_id]:
                    self._subscribers[run_id].remove(queue)
                    await self._cleanup(run_id)
    
    async def _cleanup(self, run_id: str) -> None:
        """Clean up empty subscribers"""
        if run_id in self._subscribers and not self._subscribers[run_id]:
            del self._subscribers[run_id]
    
    async def emit(self, event_type: str, data: Any, run_id: Optional[str] = None) -> None:
        """Emit an event to subscribers"""
        run_id = run_id or self._run_id
        if not run_id:
            logger.warning("No run_id provided for event emission")
            return
        
        event = {
            "type": event_type,
            "data": data,
            "run_id": run_id,
            "timestamp": datetime.now().isoformat()
        }
        
        async with self._lock:
            if run_id in self._subscribers:
                # Remove closed queues
                active_queues = []
                for queue in self._subscribers[run_id]:
                    try:
                        await queue.put(event)
                        active_queues.append(queue)
                    except Exception:
                        # Queue is closed
                        pass
                self._subscribers[run_id] = active_queues
    
    async def emit_progress(self, progress: float, message: str, run_id: Optional[str] = None) -> None:
        """Emit progress event"""
        await self.emit(
            "progress",
            {"progress": progress, "message": message},
            run_id
        )
    
    async def emit_start(self, message: str, run_id: Optional[str] = None) -> None:
        """Emit start event"""
        await self.emit("start", {"message": message}, run_id)
    
    async def emit_complete(self, result: Any, run_id: Optional[str] = None) -> None:
        """Emit complete event"""
        await self.emit("complete", {"result": result}, run_id)
    
    async def emit_error(self, error: str, run_id: Optional[str] = None) -> None:
        """Emit error event"""
        await self.emit("error", {"error": error}, run_id)
    
    async def stream(self, run_id: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream events for a run (for SSE)"""
        queue = await self.subscribe(run_id)
        
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield event
                except asyncio.TimeoutError:
                    # Send heartbeat
                    yield {"type": "heartbeat", "timestamp": datetime.now().isoformat()}
        except asyncio.CancelledError:
            pass
        finally:
            await self.unsubscribe(run_id, queue)
    
    def format_sse(self, event: Dict[str, Any]) -> str:
        """Format event as SSE (Server-Sent Events)"""
        return f"data: {json.dumps(event)}\n\n"


# Singleton instance
_event_streamer: Optional[EventStreamer] = None


def get_event_streamer() -> EventStreamer:
    """Get global event streamer instance"""
    global _event_streamer
    if _event_streamer is None:
        _event_streamer = EventStreamer()
    return _event_streamer
