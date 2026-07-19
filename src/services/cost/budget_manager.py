"""
Budget Manager - Quản lý ngân sách user
"""

from typing import Dict, Any, Optional
from datetime import datetime
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class BudgetManager:
    """Quản lý ngân sách user"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._budgets: Dict[str, Dict] = {}
    
    async def get_budget(self, user_id: str) -> Dict[str, Any]:
        """Lấy thông tin ngân sách"""
        return self._budgets.get(user_id, {"total": 100.0, "used": 0.0, "remaining": 100.0})
    
    async def create_budget(self, user_id: str, total: float) -> Dict[str, Any]:
        """Tạo ngân sách mới"""
        self._budgets[user_id] = {
            "total": total,
            "used": 0.0,
            "remaining": total,
            "created_at": datetime.now().isoformat()
        }
        return self._budgets[user_id]
    
    async def deduct(self, user_id: str, amount: float) -> bool:
        """Trừ tiền từ ngân sách"""
        if user_id not in self._budgets:
            return False
        if self._budgets[user_id]["remaining"] < amount:
            return False
        self._budgets[user_id]["used"] += amount
        self._budgets[user_id]["remaining"] -= amount
        return True
    
    async def has_budget(self, user_id: str, amount: float) -> bool:
        """Kiểm tra còn đủ ngân sách không"""
        if user_id not in self._budgets:
            return False
        return self._budgets[user_id]["remaining"] >= amount
