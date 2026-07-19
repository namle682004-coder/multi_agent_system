"""
Retry Handler - Handle task retries
"""

from typing import Dict, Any, Optional
import asyncio
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RetryHandler:
    """Handle task retries"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.max_retries = self.config.get("max_retries", 3)
        self.backoff = self.config.get("backoff", 2.0)
    
    async def handle_retry(self, task: Dict[str, Any], error: Exception) -> Dict[str, Any]:
        """Handle retry logic"""
        retry_count = task.get("retry_count", 0) + 1
        task["retry_count"] = retry_count
        
        if retry_count < self.max_retries:
            wait_time = self.backoff ** retry_count
            logger.info(f"Retrying task {task.get('id')} in {wait_time}s (attempt {retry_count})")
            await asyncio.sleep(wait_time)
            return {"should_retry": True, "task": task, "wait_time": wait_time}
        else:
            logger.error(f"Task {task.get('id')} failed after {retry_count} retries")
            return {"should_retry": False, "task": task}
    
    async def should_retry(self, task: Dict[str, Any]) -> bool:
        """Check if task should be retried"""
        retry_count = task.get("retry_count", 0)
        return retry_count < self.max_retries
