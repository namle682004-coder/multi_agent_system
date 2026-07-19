"""Cost models"""
from pydantic import BaseModel

class CostEstimate(BaseModel):
    estimated_cost: float
    input_tokens: int
    output_tokens: int
    model: str
