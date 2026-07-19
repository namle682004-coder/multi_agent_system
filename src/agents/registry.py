from __future__ import annotations
"""Agent Registry - Quản lý tất cả agents"""
from typing import Dict, Optional, List
from src.agents.base import BaseAgent
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class AgentRegistry:
    """Registry để quản lý tất cả agents"""
    
    _instance = None
    _agents: Dict[str, BaseAgent] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register(self, agent: BaseAgent) -> None:
        """Đăng ký agent vào registry"""
        name = agent.get_name()
        if name in self._agents:
            logger.warning(f"Agent {name} already registered, overwriting")
        self._agents[name] = agent
        logger.info(f"Registered agent: {name}")
    
    def get(self, name: str) -> Optional[BaseAgent]:
        """Lấy agent theo tên"""
        return self._agents.get(name)
    
    def list(self) -> List[str]:
        """Danh sách tất cả agent đã đăng ký"""
        return list(self._agents.keys())
    
    def get_all(self) -> Dict[str, BaseAgent]:
        """Lấy tất cả agents"""
        return self._agents
    
    def clear(self) -> None:
        """Xóa tất cả agents (dùng cho test)"""
        self._agents.clear()