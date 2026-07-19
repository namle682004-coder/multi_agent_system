"""Cost schemas"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class CostEntry(BaseModel):
    """Cost entry model"""
    id: str = Field(..., description="Cost entry ID")
    run_id: str = Field(..., description="Run ID")
    user_id: str = Field(..., description="User ID")
    model: str = Field(..., description="Model name")
    input_tokens: int = Field(0, ge=0)
    output_tokens: int = Field(0, ge=0)
    total_tokens: int = Field(0, ge=0)
    cost: float = Field(0.0, ge=0.0)
    currency: str = Field("USD", description="Currency")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        from_attributes = True

class CostSummary(BaseModel):
    """Cost summary model"""
    user_id: str = Field(..., description="User ID")
    total_cost: float = Field(0.0, ge=0.0)
    total_tokens: int = Field(0, ge=0)
    total_runs: int = Field(0, ge=0)
    average_cost_per_run: float = Field(0.0, ge=0.0)
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    breakdown: Dict[str, float] = Field(default_factory=dict)
    
    class Config:
        from_attributes = True
