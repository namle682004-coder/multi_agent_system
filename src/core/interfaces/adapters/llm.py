"""LLM Provider Interface"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class ILLMProvider(ABC):
    """Interface for LLM providers"""
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat completion"""
        pass
    
    @abstractmethod
    async def chat_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """Send chat with tools"""
        pass
