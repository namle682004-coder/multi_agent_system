from __future__ import annotations
"""Loader Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class LoaderTool(BaseTool):
    def get_name(self) -> str:
        return "loader"
    
    def get_description(self) -> str:
        return "Load file content"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        file_path = params.get("file_path", "")
        logger.info(f"Loading: {file_path}")
        return {"content": f"Content from {file_path}", "file_path": file_path}
