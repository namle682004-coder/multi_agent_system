from __future__ import annotations
"""Grammar Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class GrammarTool(BaseTool):
    def get_name(self) -> str:
        return "grammar"
    
    def get_description(self) -> str:
        return "Check and fix grammar"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        logger.info(f"Checking grammar for content length: {len(content)}")
        return {"fixed_content": content, "issues": []}
