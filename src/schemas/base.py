"""Base schemas - Shared Pydantic models"""
from datetime import datetime
from typing import Optional, Generic, TypeVar, Any
from pydantic import BaseModel, Field

T = TypeVar('T')

class BaseSchema(BaseModel):
    """Base schema with common fields"""
    id: Optional[str] = Field(None, description="Unique identifier")
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default_factory=datetime.now)
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper"""
    items: list[T] = Field(default_factory=list)
    total: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)
    has_more: bool = False
    
    class Config:
        from_attributes = True
