"""
RabbitMQ Worker - Worker using RabbitMQ
"""

import json
from typing import Dict, Any, Optional, Callable
import asyncio
import aio_pika
from aio_pika import connect_robust, Message, IncomingMessage
from src.workers.common.base_worker import BaseWorker
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RabbitMQWorker(BaseWorker):
    """Worker using RabbitMQ message queue"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.connection = None
        self.channel = None
        self.queue_name = self.config.get("queue_name", "tasks")
        self._handlers: Dict[str, Callable] = {}
    
    async def start(self) -> None:
        """Start the worker"""
        try:
            self.connection = await connect_robust(
                host=self.config.get("rabbitmq_host", "localhost"),
                port=self.config.get("rabbitmq_port", 5672),
                login=self.config.get("rabbitmq_user", "guest"),
                password=self.config.get("rabbitmq_password", "guest"),
                virtualhost=self.config.get("rabbitmq_vhost", "/"),
            )
            self.channel = await self.connection.channel()
            
            # Declare queue
            await self.channel.declare_queue(
                self.queue_name,
                durable=True
            )
            
            # Set prefetch
            await self.channel.set_qos(prefetch_count=1)
            
            self.is_running = True
            logger.info(f"RabbitMQ worker started: {self.queue_name}")
            
            # Start consuming
            await self._consume()
            
        except Exception as e:
            logger.error(f"Failed to start RabbitMQ worker: {e}")
            raise
    
    async def stop(self) -> None:
        """Stop the worker"""
        self.is_running = False
        if self.connection:
            await self.connection.close()
            logger.info("RabbitMQ worker stopped")
    
    async def _consume(self) -> None:
        """Consume messages from queue"""
        async with self.channel.iterator() as queue_iter:
            async for message in queue_iter:
                await self.process_message(message)
    
    async def process_message(self, message: IncomingMessage) -> None:
        """Process a received message"""
        try:
            async with message.process():
                body = json.loads(message.body.decode())
                logger.info(f"Received message: {body}")
                
                # Execute handler
                handler = self._handlers.get(body.get("type", "default"))
                if handler:
                    result = await handler(body)
                    await self.acknowledge(message, result)
                else:
                    logger.warning(f"No handler for type: {body.get('type')}")
                    await self.reject(message)
                    
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await self.reject(message)
    
    async def acknowledge(self, message: IncomingMessage, result: Any) -> None:
        """Acknowledge message"""
        await message.ack()
        logger.info(f"Message acknowledged: {message.delivery_tag}")
    
    async def reject(self, message: IncomingMessage) -> None:
        """Reject message"""
        await message.nack(requeue=False)
        logger.warning(f"Message rejected: {message.delivery_tag}")
    
    async def publish_message(self, routing_key: str, data: Dict[str, Any]) -> None:
        """Publish a message"""
        if not self.channel:
            await self.start()
        
        message = Message(
            body=json.dumps(data).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )
        
        await self.channel.default_exchange.publish(
            message,
            routing_key=routing_key
        )
        logger.info(f"Message published: {routing_key}")
    
    def register_handler(self, message_type: str, handler: Callable) -> None:
        """Register a message handler"""
        self._handlers[message_type] = handler
        logger.info(f"Handler registered for type: {message_type}")


class WorkerPool:
    """Pool of RabbitMQ workers"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.workers: Dict[str, RabbitMQWorker] = {}
        self.queue_name = self.config.get("queue_name", "tasks")
    
    async def add_worker(self, worker_id: str, config: Optional[Dict[str, Any]] = None) -> None:
        """Add a worker to the pool"""
        worker_config = config or self.config
        worker_config["queue_name"] = f"{self.queue_name}_{worker_id}"
        worker = RabbitMQWorker(worker_config)
        self.workers[worker_id] = worker
        await worker.start()
        logger.info(f"Added worker: {worker_id}")
    
    async def remove_worker(self, worker_id: str) -> None:
        """Remove a worker from the pool"""
        if worker_id in self.workers:
            await self.workers[worker_id].stop()
            del self.workers[worker_id]
            logger.info(f"Removed worker: {worker_id}")
    
    async def broadcast(self, data: Dict[str, Any]) -> None:
        """Broadcast message to all workers"""
        for worker in self.workers.values():
            await worker.publish_message(self.queue_name, data)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of all workers"""
        health = {}
        for worker_id, worker in self.workers.items():
            health[worker_id] = await worker.health_check()
        return health
