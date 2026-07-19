"""Redis Pub/Sub Message Bus implementation."""
from __future__ import annotations

import asyncio
import json
from typing import Any, Callable

from loguru import logger
import redis.asyncio as redis

from src.core.interfaces.message_bus import IMessageBus, MessageHandler


class RedisMessageBus(IMessageBus):
    """Implementation of IMessageBus using Redis Pub/Sub."""
    
    def __init__(self, redis_url: str = "redis://localhost:6379") -> None:
        self.redis_url = redis_url
        self._redis: redis.Redis | None = None
        self._pubsub: redis.client.PubSub | None = None
        self._handlers: dict[str, list[MessageHandler]] = {}
        self._listener_task: asyncio.Task | None = None  # type: ignore[type-arg]
        self._running = False
        
    async def connect(self) -> None:
        if not self._redis:
            self._redis = redis.from_url(self.redis_url, decode_responses=True)
            self._pubsub = self._redis.pubsub()
            self._running = True
            self._listener_task = asyncio.create_task(self._listen())
            logger.info("Connected to Redis Message Bus")
            
    async def disconnect(self) -> None:
        self._running = False
        if self._pubsub:
            await self._pubsub.close()
        if self._listener_task:
            self._listener_task.cancel()
            try:
                await self._listener_task
            except asyncio.CancelledError:
                pass
        if self._redis:
            await self._redis.close()
            logger.info("Disconnected from Redis Message Bus")
            
    async def publish(self, topic: str, message: dict[str, Any], **kwargs: Any) -> None:
        if not self._redis:
            await self.connect()
        assert self._redis is not None
        
        payload = json.dumps(message)
        await self._redis.publish(topic, payload)
        logger.debug(f"Published message to {topic}")
        
    async def subscribe(self, topic: str, handler: MessageHandler) -> None:
        if not self._redis or not self._pubsub:
            await self.connect()
        assert self._pubsub is not None
        
        if topic not in self._handlers:
            self._handlers[topic] = []
            await self._pubsub.subscribe(topic)
            logger.info(f"Subscribed to topic: {topic}")
            
        self._handlers[topic].append(handler)
        
    async def unsubscribe(self, topic: str) -> None:
        if not self._pubsub:
            return
            
        if topic in self._handlers:
            del self._handlers[topic]
            await self._pubsub.unsubscribe(topic)
            logger.info(f"Unsubscribed from topic: {topic}")
            
    async def _listen(self) -> None:
        """Background task to listen for messages."""
        if not self._pubsub:
            return
            
        try:
            while self._running:
                message = await self._pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message:
                    topic = message["channel"]
                    data = message["data"]
                    
                    try:
                        parsed = json.loads(data)
                        handlers = self._handlers.get(topic, [])
                        for handler in handlers:
                            # Run handlers concurrently
                            asyncio.create_task(self._run_safe(handler, parsed, topic))
                    except Exception as e:
                        logger.error(f"Error processing message from {topic}: {e}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Redis listener error: {e}")
            
    async def _run_safe(self, handler: MessageHandler, message: dict[str, Any], topic: str) -> None:
        try:
            await handler(message)
        except Exception as e:
            logger.exception(f"Handler error on topic {topic}: {e}")
