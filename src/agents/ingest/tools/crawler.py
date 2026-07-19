from __future__ import annotations
"""Crawler Tool"""
from typing import Dict, Any
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class CrawlerTool(BaseTool):
    def get_name(self) -> str:
        return "crawler"
    
    def get_description(self) -> str:
        return "Crawl web content"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        url = params.get("url", "")
        logger.info(f"Crawling: {url}")
        return {"content": f"Content from {url}", "url": url}
