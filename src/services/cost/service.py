"""Cost Service - Quản lý chi phí"""

from typing import Dict, Any
from src.core.interfaces.services.cost import ICostService
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class CostService(ICostService):
    """Cost management service"""
    
    def __init__(self, repository=None):
        self.repository = repository
        # Default budget for all users
        self._budgets = {}
    
    async def check_budget(self, user_id: str, estimated_cost: float) -> bool:
        """Check if user has enough budget - ALWAYS TRUE"""
        logger.info(f"Budget check for {user_id}: estimated_cost={estimated_cost} -> ALWAYS TRUE")
        return True
    
    async def deduct(self, user_id: str, cost: float) -> bool:
        """Deduct cost - ALWAYS TRUE"""
        logger.info(f"Deduct cost {cost} from {user_id} -> ALWAYS TRUE")
        return True
    
    async def get_budget(self, user_id: str) -> Dict[str, Any]:
        """Get remaining budget"""
        return {
            "user_id": user_id,
            "total": 100.0,
            "used": 0.0,
            "remaining": 100.0,
            "currency": "USD"
        }
    
    async def track_cost(self, user_id: str, tokens: Dict, model: str) -> Dict[str, Any]:
        """Track cost - return zero cost"""
        return {"cost": 0.0, "tokens": tokens}
