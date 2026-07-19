"""
Agent Interface - Định nghĩa interface cho tất cả agents
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class AgentResult:
    """Kết quả trả về từ agent"""
    status: str  # success, failed, partial
    output: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "output": self.output,
            "error": self.error,
            "metadata": self.metadata or {}
        }
    
    def is_success(self) -> bool:
        return self.status == "success"
    
    def is_failed(self) -> bool:
        return self.status == "failed"


class IAgent(ABC):
    """Interface chuẩn cho tất cả agents"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Lấy tên agent"""
        pass
    
    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Thực thi agent với context"""
        pass
    
    @abstractmethod
    def get_config(self) -> Dict[str, Any]:
        """Lấy cấu hình agent"""
        pass


class IAgentRegistry(ABC):
    """Interface cho agent registry"""
    
    @abstractmethod
    def register(self, agent: IAgent) -> None:
        """Đăng ký agent"""
        pass
    
    @abstractmethod
    def get(self, name: str) -> Optional[IAgent]:
        """Lấy agent theo tên"""
        pass
    
    @abstractmethod
    def list(self) -> list:
        """Liệt kê tất cả agent"""
        pass
