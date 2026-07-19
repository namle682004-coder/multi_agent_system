"""Cost Value Objects"""
from dataclasses import dataclass
from enum import Enum
import uuid


class Currency(str, Enum):
    USD = "USD"
    EUR = "EUR"
    VND = "VND"


@dataclass(frozen=True)
class CostId:
    value: str
    
    @classmethod
    def generate(cls) -> "CostId":
        return cls(str(uuid.uuid4())[:8])


@dataclass(frozen=True)
class BudgetId:
    value: str
    
    @classmethod
    def generate(cls) -> "BudgetId":
        return cls(str(uuid.uuid4())[:8])
