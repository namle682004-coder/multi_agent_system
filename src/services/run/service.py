"""Run Service - Quản lý run"""
from typing import Dict, Any, Optional
from src.core.interfaces.services.run import IRunService
from src.infrastructure.repositories.run_repo import RunRepository
from src.core.interfaces.repositories.run import IRunRepository
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class RunService(IRunService):
    def __init__(self, repository: IRunRepository):
        self.repository = repository
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return await self.repository.create(data)
    
    async def get(self, run_id: str) -> Optional[Dict[str, Any]]:
        return await self.repository.get(run_id)
    
    async def update(self, run_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        return await self.repository.update(run_id, data)
    
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        return await self.repository.list(filters, limit, offset)
    
    async def delete(self, run_id: str) -> bool:
        return await self.repository.delete(run_id)
