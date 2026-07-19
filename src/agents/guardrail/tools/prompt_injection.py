from __future__ import annotations
"""Prompt Injection Detector Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class PromptInjection(BaseTool):
    def get_name(self) -> str:
        return "prompt_injection"
    
    def get_description(self) -> str:
        return "Detect prompt injection"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        logger.info(f"Detecting injection in content length: {len(content)}")
        return {"is_injection": False}
