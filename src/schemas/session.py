"""Session schemas"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class SessionCreate(BaseModel):
    """Session creation model"""
    user_id: str = Field(..., description="User ID")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    expires_in: Optional[int] = Field(3600, description="Expiration in seconds")
    
    class Config:
        from_attributes = True

class Session(BaseModel):
    """Full session model"""
    id: str = Field(..., description="Session ID")
    user_id: str = Field(..., description="User ID")
    token: str = Field(..., description="Session token")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    expires_at: datetime = Field(..., description="Expiration timestamp")
    is_active: bool = Field(True, description="Is session active")
    
    class Config:
        from_attributes = True
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at
