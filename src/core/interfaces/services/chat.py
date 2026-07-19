"""Chat Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.schemas.chat import ChatRequest, ChatResponse

class IChatService(ABC):
    @abstractmethod
    async def process(self, request: ChatRequest) -> ChatResponse:
        pass
    
    @abstractmethod
    async def get_history(self, session_id: str, limit: int) -> list:
        pass
    
    @abstractmethod
    async def clear_history(self, session_id: str) -> bool:
        pass
