"""Human loop policy"""
from typing import Dict, Any

class HumanLoopPolicy:
    @staticmethod
    def should_approve(content: str, score: float) -> bool:
        """Determine if content needs human approval"""
        return score < 0.8
