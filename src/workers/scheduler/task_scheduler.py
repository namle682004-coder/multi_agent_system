"""
Task Scheduler - Schedule tasks
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class TaskScheduler:
    """Schedule tasks"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._scheduled: Dict[str, Dict] = {}
    
    async def schedule(self, task: Dict[str, Any], schedule_time: Optional[datetime] = None) -> str:
        """Schedule a task"""
        task_id = task.get("id", "unknown")
        self._scheduled[task_id] = {
            "task": task,
            "scheduled_at": schedule_time or datetime.now(),
            "status": "scheduled"
        }
        logger.info(f"Scheduled task: {task_id}")
        return task_id
    
    async def cancel(self, task_id: str) -> bool:
        """Cancel a scheduled task"""
        if task_id in self._scheduled:
            self._scheduled[task_id]["status"] = "cancelled"
            return True
        return False
    
    async def list_scheduled(self) -> List[Dict[str, Any]]:
        """List all scheduled tasks"""
        return list(self._scheduled.values())
