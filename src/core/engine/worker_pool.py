from __future__ import annotations
"""Worker pool for concurrent task execution"""
import asyncio
from typing import Callable, Any, List

class WorkerPool:
    """Quản lý số lượng worker xử lý task song song"""

    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.semaphore = asyncio.Semaphore(max_workers)

    async def submit(self, func: Callable, *args, **kwargs) -> Any:
        """Submit task vào pool"""
        async with self.semaphore:
            return await func(*args, **kwargs)

    async def map(self, func: Callable, items: List[Any]) -> List[Any]:
        """Chạy song song một danh sách items"""
        tasks = [self.submit(func, item) for item in items]
        return await asyncio.gather(*tasks)
