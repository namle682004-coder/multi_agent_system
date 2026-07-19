"""Token models"""
from pydantic import BaseModel

class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0

class TokenEstimate(BaseModel):
    estimated_input: int
    estimated_output: int
    estimated_total: int
