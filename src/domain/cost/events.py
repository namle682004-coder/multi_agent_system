"""Cost Domain Events"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class DomainEvent:
    event_type: str
    timestamp: datetime
    data: Any


@dataclass
class BudgetChecked(DomainEvent):
    def __init__(self, user_id: str, budget_id: str, amount: float):
        super().__init__(
            event_type="budget.checked",
            timestamp=datetime.now(),
            data={"user_id": user_id, "budget_id": budget_id, "amount": amount}
        )


@dataclass
class CostDeducted(DomainEvent):
    def __init__(self, budget_id: str, cost_id: str, amount: float):
        super().__init__(
            event_type="cost.deducted",
            timestamp=datetime.now(),
            data={"budget_id": budget_id, "cost_id": cost_id, "amount": amount}
        )


@dataclass
class BudgetExceeded(DomainEvent):
    def __init__(self, user_id: str, budget_id: str, amount: float):
        super().__init__(
            event_type="budget.exceeded",
            timestamp=datetime.now(),
            data={"user_id": user_id, "budget_id": budget_id, "amount": amount}
        )
