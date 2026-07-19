"""
Token Service - Token management
"""

from typing import Dict, Any
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class TokenService:
    """Token management service"""
    
    async def count(self, text: str) -> int:
        """Count tokens in text"""
        return len(text.split()) // 2
    
    async def estimate(self, text: str) -> Dict[str, int]:
        """Estimate token usage"""
        return {"input": self.count(text), "output": self.count(text)}
