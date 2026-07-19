from __future__ import annotations
"""Message Bus - Communication between agents"""

from typing import Dict, Any, Optional, List, Callable, Awaitable
from uuid import UUID
import asyncio
from collections import defaultdict
from loguru import logger

from .agent_message import AgentMessage, MessageType, MessageStatus


class MessageBus:
    """Message bus for inter-agent communication"""
    
    def __init__(self):
        self.messages: Dict[UUID, AgentMessage] = {}
        self.queue: asyncio.Queue = asyncio.Queue()
        self.subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self.running = False
        self._task: Optional[asyncio.Task] = None
    
    async def send(self, message: AgentMessage) -> UUID:
        """Send a message"""
        self.messages[message.message_id] = message
        await self.queue.put(message)
        logger.debug(f"Message {message.message_id} sent: {message.type.value}")
        return message.message_id
    
    async def send_task(
        self,
        from_agent: str,
        to_agent: str,
        task_id: UUID,
        payload: Dict,
    ) -> UUID:
        """Send a task assignment message"""
        message = AgentMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            task_id=task_id,
            type=MessageType.TASK_ASSIGN,
            payload=payload,
        )
        return await self.send(message)
    
    async def send_result(
        self,
        from_agent: str,
        to_agent: str,
        task_id: UUID,
        result: Any,
    ) -> UUID:
        """Send a task result message"""
        message = AgentMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            task_id=task_id,
            type=MessageType.TASK_RESULT,
            payload={"result": result},
            status=MessageStatus.COMPLETED,
        )
        return await self.send(message)
    
    async def send_error(
        self,
        from_agent: str,
        to_agent: str,
        task_id: UUID,
        error: str,
    ) -> UUID:
        """Send a task error message"""
        message = AgentMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            task_id=task_id,
            type=MessageType.TASK_ERROR,
            payload={"error": error},
            status=MessageStatus.FAILED,
        )
        return await self.send(message)
    
    def subscribe(self, agent_type: str, callback: Callable[[AgentMessage], Awaitable[None]]):
        """Subscribe to messages for an agent type"""
        self.subscribers[agent_type].append(callback)
        logger.debug(f"Subscribed {agent_type} to message bus")
    
    def unsubscribe(self, agent_type: str, callback: Callable):
        """Unsubscribe from messages"""
        if agent_type in self.subscribers:
            try:
                self.subscribers[agent_type].remove(callback)
            except ValueError:
                pass
    
    async def _process_messages(self):
        """Process messages from queue"""
        while self.running:
            try:
                message = await self.queue.get()
                await self._dispatch_message(message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    async def _dispatch_message(self, message: AgentMessage):
        """Dispatch message to subscribers"""
        # Get subscribers for the target agent
        target = message.to_agent
        callbacks = self.subscribers.get(target, [])
        
        if not callbacks:
            logger.warning(f"No subscribers for agent: {target}")
            return
        
        # Dispatch to all subscribers
        for callback in callbacks:
            try:
                await callback(message)
            except Exception as e:
                logger.error(f"Error in callback for {target}: {e}")
    
    async def start(self):
        """Start the message bus"""
        if self.running:
            return
        
        self.running = True
        self._task = asyncio.create_task(self._process_messages())
        logger.info("Message bus started")
    
    async def stop(self):
        """Stop the message bus"""
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Message bus stopped")
    
    def get_message(self, message_id: UUID) -> Optional[AgentMessage]:
        """Get a message by ID"""
        return self.messages.get(message_id)
    
    def get_messages_by_task(self, task_id: UUID) -> List[AgentMessage]:
        """Get all messages for a task"""
        return [m for m in self.messages.values() if m.task_id == task_id]
    
    def get_messages_by_agent(self, agent: str) -> List[AgentMessage]:
        """Get all messages for an agent"""
        return [m for m in self.messages.values() if m.to_agent == agent or m.from_agent == agent]