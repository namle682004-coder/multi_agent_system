# src/core/interfaces/services/token.py
"""Token Service Interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List


class ITokenService(ABC):
    """Interface cho Token Service"""
    
    @abstractmethod
    async def count(self, text: str, model: str = "gpt-4") -> int:
        """
        Đếm số token trong text
        
        Args:
            text: Text cần đếm
            model: Model name
            
        Returns:
            int: Số token
        """
        pass
    
    @abstractmethod
    async def count_messages(self, messages: List[Dict[str, str]], model: str = "gpt-4") -> int:
        """
        Đếm số token trong messages
        
        Args:
            messages: List of messages
            model: Model name
            
        Returns:
            int: Số token
        """
        pass
    
    @abstractmethod
    async def estimate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
        model: str = "gpt-4",
    ) -> float:
        """
        Ước tính chi phí
        
        Args:
            input_tokens: Số token input
            output_tokens: Số token output
            model: Model name
            
        Returns:
            float: Estimated cost in USD
        """
        pass
    
    @abstractmethod
    async def get_pricing(self, model: str) -> Dict[str, float]:
        """
        Lấy giá cho model
        
        Args:
            model: Model name
            
        Returns:
            Dict: {"input": price_per_1k, "output": price_per_1k}
        """
        pass