"""Guardrail Service Interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any

class IGuardrailService(ABC):
    @abstractmethod
    async def check(self, content: str, direction: str = "input") -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def validate(self, content: str, rules: list) -> Dict[str, Any]:
        pass
