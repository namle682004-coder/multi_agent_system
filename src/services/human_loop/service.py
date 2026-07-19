"""Human Loop Service - Human approval"""
from typing import Dict, Any, Optional
from src.core.interfaces.services.human_loop import IHumanLoopService
from src.infrastructure.repositories.approval_repo import ApprovalRepository
from src.core.interfaces.services.run import IRunService
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class HumanLoopService(IHumanLoopService):
    def __init__(self, repository: ApprovalRepository, run_service: IRunService):
        self.repository = repository
        self.run_service = run_service
    
    async def request_approval(self, content: str, context: Dict) -> Dict[str, Any]:
        approval = await self.repository.create({
            "content": content,
            "context": context,
            "status": "pending"
        })
        return {"approved": False, "approval_id": approval.get("id")}
    
    async def get_status(self, approval_id: str) -> Dict[str, Any]:
        return await self.repository.get(approval_id)
    
    async def resolve(self, approval_id: str, approved: bool, feedback: Optional[str] = None) -> Dict[str, Any]:
        return await self.repository.update(approval_id, {
            "status": "approved" if approved else "rejected",
            "feedback": feedback
        })
