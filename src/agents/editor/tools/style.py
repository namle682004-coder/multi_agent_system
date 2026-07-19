from __future__ import annotations
"""Style Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class StyleTool(BaseTool):
    def get_name(self) -> str:
        return "style"
    
    def get_description(self) -> str:
        return "Improve writing style"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        style = params.get("style", "formal")
        logger.info(f"Improving style: {style}")
        return {"improved_content": content, "changes": []}
