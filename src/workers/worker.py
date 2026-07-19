"""
Worker Manager - Main worker entry point
"""

from typing import Dict, Any, Optional
from src.workers.common.base_worker import BaseWorker
from src.workers.executors.agent_executor import AgentExecutor
from src.workers.executors.task_executor import TaskExecutor
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class WorkerManager:
    """Manage workers"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.agent_executor = AgentExecutor(config)
        self.task_executor = TaskExecutor(config)
        self.workers: Dict[str, BaseWorker] = {}
    
    async def register_worker(self, name: str, worker: BaseWorker) -> None:
        """Register a worker"""
        self.workers[name] = worker
        logger.info(f"Worker registered: {name}")
    
    async def start_all(self) -> None:
        """Start all workers"""
        for name, worker in self.workers.items():
            await worker.start()
            logger.info(f"Worker started: {name}")
    
    async def stop_all(self) -> None:
        """Stop all workers"""
        for name, worker in self.workers.items():
            await worker.stop()
            logger.info(f"Worker stopped: {name}")
    
    async def submit_task(self, task: Dict[str, Any]) -> str:
        """Submit a task"""
        return await self.agent_executor.execute(task)
    
    async def get_status(self, task_id: str) -> Dict[str, Any]:
        """Get task status"""
        return await self.agent_executor.get_status(task_id)
