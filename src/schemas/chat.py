"""
Chat schemas - Pydantic models for chat functionality

This module defines the request/response models for chat interactions,
including message validation, status tracking, and metadata.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ChatStatus(str, Enum):
    """Status of a chat response"""
    COMPLETED = "completed"
    PROCESSING = "processing"
    FAILED = "failed"
    BLOCKED = "blocked"
    REJECTED = "rejected"
    PENDING_APPROVAL = "pending_approval"


class ChatRequest(BaseModel):
    """
    Chat request model - Sent by user
    
    Attributes:
        message: User message content (1-10000 characters)
        user_id: Unique identifier of the user
        session_id: Optional session identifier for conversation continuity
        context: Additional context data for the chat
        idempotency_key: Optional key to prevent duplicate processing
        trace_id: Optional trace ID for observability
    """
    message: str = Field(..., min_length=1, max_length=10000, description="User message")
    user_id: str = Field(..., min_length=1, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
    idempotency_key: Optional[str] = Field(None, description="Idempotency key for duplicate prevention")
    trace_id: Optional[str] = Field(None, description="Trace ID for observability")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Hello, how are you?",
                "user_id": "user_123",
                "session_id": "session_456",
                "context": {"source": "web"},
            }
        }


class ChatResponse(BaseModel):
    """
    Chat response model - Returned to user
    
    Attributes:
        run_id: Unique identifier for the processing run
        message: Response message content
        status: Status of the chat processing
        metadata: Additional metadata about the response
        error: Error message if status is FAILED
    """
    run_id: Optional[str] = Field(None, description="Run identifier")
    message: str = Field(..., description="Response message")
    status: ChatStatus = Field(default=ChatStatus.COMPLETED, description="Response status")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    error: Optional[str] = Field(None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "run_id": "run_123",
                "message": "Hello! I'm doing well, thank you for asking.",
                "status": "completed",
                "metadata": {"tokens_used": 150, "execution_time": 1.2},
            }
        }
