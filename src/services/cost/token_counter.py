"""
Token Counter - Đếm số token
"""

from typing import List, Dict, Any
import tiktoken
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class TokenCounter:
    """Đếm token cho các model khác nhau"""
    
    PRICING = {
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-3.5-turbo": {"input": 0.001, "output": 0.002},
        "claude-3-opus": {"input": 0.015, "output": 0.075},
        "claude-3-sonnet": {"input": 0.003, "output": 0.015},
    }
    
    def __init__(self):
        self.encoders = {}
    
    def _get_encoder(self, model: str):
        if model not in self.encoders:
            try:
                self.encoders[model] = tiktoken.encoding_for_model(model)
            except:
                self.encoders[model] = tiktoken.get_encoding("cl100k_base")
        return self.encoders[model]
    
    def count_tokens(self, text: str, model: str = "gpt-4") -> int:
        encoder = self._get_encoder(model)
        return len(encoder.encode(text))
    
    def count_messages(self, messages: List[Dict[str, str]], model: str = "gpt-4") -> int:
        total = 0
        for msg in messages:
            total += self.count_tokens(msg.get("content", ""), model)
        return total
    
    def estimate_cost(self, input_tokens: int, output_tokens: int, model: str = "gpt-4") -> float:
        pricing = self.PRICING.get(model, {"input": 0.01, "output": 0.03})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost
