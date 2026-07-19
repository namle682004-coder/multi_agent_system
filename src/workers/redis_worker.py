"""Redis Worker — listens to Redis Pub/Sub for tasks."""
from __future__ import annotations

import json
from typing import Any

from loguru import logger

from src.core.base.base_worker import BaseWorker
from src.core.types.task import Task
from src.core.redis_bus import RedisMessageBus


class RedisWorker(BaseWorker):
    """Worker that consumes tasks from Redis Pub/Sub."""
    
    def __init__(self, topic: str, bus: RedisMessageBus, handler: Any) -> None:
        super().__init__()
        self.topic = topic
        self.bus = bus
        self.handler = handler
        
    async def start(self) -> None:
        await self.bus.subscribe(self.topic, self.process)
        await super().start()
        logger.info(f"Redis Worker started listening on {self.topic}")
        
    async def stop(self) -> None:
        await self.bus.unsubscribe(self.topic)
        await super().stop()
        logger.info(f"Redis Worker stopped listening on {self.topic}")
        
    async def process(self, message: Any) -> None:
        """Process a task message from the bus."""
        if not message:
            return
            
        try:
            # message is already parsed dict if using our RedisMessageBus
            task = Task.model_validate(message)
            logger.info(f"Worker received task: {task.id}")
            
            # Execute the handler (agent execution)
            await self.handler(task)
            
        except Exception as e:
            logger.error(f"Worker failed to process message: {e}")
