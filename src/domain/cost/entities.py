"""Cost Domain Entities"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class Cost:
    id: str
    run_id: str
    user_id: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost: float
    currency: str
    metadata: Dict[str, Any]
    created_at: datetime


@dataclass
class Budget:
    id: str
    user_id: str
    total: float
    used: float
    remaining: float
    currency: str
    created_at: datetime
    updated_at: datetime


@dataclass
class Transaction:
    id: str
    budget_id: str
    cost_id: str
    amount: float
    type: str
    description: str
    created_at: datetime
