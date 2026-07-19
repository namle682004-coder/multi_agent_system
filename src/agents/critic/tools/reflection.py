from __future__ import annotations
"""Reflection Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class ReflectionTool(BaseTool):
    def get_name(self) -> str:
        return "reflection"
    
    def get_description(self) -> str:
        return "Reflect on content"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        logger.info(f"Reflecting on content length: {len(content)}")
        return {"reflection": "Content is good", "issues": []}
