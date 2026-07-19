"""
Summarizer - Summarize short-term memory
"""

from typing import List, Dict, Any
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class Summarizer:
    """Summarize memory content"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    async def summarize(self, content: List[Dict[str, Any]]) -> str:
        """Summarize content"""
        if not content:
            return "No content to summarize"
        return f"Summarized {len(content)} items"
