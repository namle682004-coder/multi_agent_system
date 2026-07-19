from __future__ import annotations
"""Outline Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class OutlineTool(BaseTool):
    def get_name(self) -> str:
        return "outline"
    
    def get_description(self) -> str:
        return "Generate outline for content"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        topic = params.get("topic", "")
        logger.info(f"Generating outline for: {topic}")
        return {"outline": f"I. Introduction\n   A. Hook: {topic}\n   B. Thesis\nII. Body\n   A. Point 1\n   B. Point 2\nIII. Conclusion"}
