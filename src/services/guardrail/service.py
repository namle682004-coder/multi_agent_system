"""Guardrail Service - Safety check"""
from typing import Dict, Any
from src.core.interfaces.services.guardrail import IGuardrailService
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class GuardrailService(IGuardrailService):
    async def check(self, content: str, direction: str = "input") -> Dict[str, Any]:
        blocked_words = ["hate", "kill", "violence"]
        for word in blocked_words:
            if word in content.lower():
                return {"safe": False, "reason": f"Blocked word: {word}"}
        return {"safe": True}
    
    async def validate(self, content: str, rules: list) -> Dict[str, Any]:
        return {"valid": True, "violations": []}
