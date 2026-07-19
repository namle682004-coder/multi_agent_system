"""
Pruner - Prune old/unimportant memories
"""

from typing import Dict, Any
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class Pruner:
    """Prune old or unimportant memories"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    async def prune(self, memories: list) -> list:
        """Prune memories"""
        return memories[:10] if len(memories) > 10 else memories
    
    async def should_prune(self, memory_count: int) -> bool:
        """Check if pruning is needed"""
        threshold = self.config.get("prune_threshold", 1000)
        return memory_count > threshold
