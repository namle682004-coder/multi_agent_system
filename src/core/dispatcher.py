"""Task Dispatcher."""
from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger

from src.core.interfaces.message_bus import IMessageBus
from src.core.types.task import Task


class Dispatcher:
    """Dispatches tasks to workers via message bus."""
    
    def __init__(self, message_bus: IMessageBus) -> None:
        self.message_bus = message_bus
        # In a real impl, we'd wait for results on a response topic
        self._results: dict[str, dict[str, Any]] = {}
        
    async def dispatch(self, task: Task) -> str:
        """Dispatch a single task to the appropriate agent queue."""
        topic = f"agent.{task.agent_type}"
        logger.debug(f"Dispatching task {task.id} to topic {topic}")
        
        await self.message_bus.publish(
            topic=topic,
            message=task.model_dump(mode="json")
        )
        return task.id
        
    async def dispatch_batch(self, tasks: list[Task]) -> list[str]:
        """Dispatch multiple tasks."""
        return await asyncio.gather(*(self.dispatch(t) for t in tasks))
        
    async def get_result(self, task_id: str, timeout: int = 300) -> dict[str, Any] | None:
        """Wait for task result (simplified)."""
        # In a real impl, we would use an asyncio.Event or similar to wait for the response
        logger.debug(f"Waiting for result for task {task_id}")
        
        # Simple polling for demonstration
        for _ in range(timeout):
            if task_id in self._results:
                return self._results.pop(task_id)
            await asyncio.sleep(1)
            
        logger.warning(f"Timeout waiting for task {task_id}")
        return None
