"""Pydantic v2 request-body schemas for inbound HTTP requests."""
from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.utils.validator import sanitize_input, validate_query


class AgentRunRequest(BaseModel):
    """Validated request to start an agent run (used by the router layer)."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    agent_type: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Registered agent type identifier",
    )
    query: str = Field(
        ...,
        min_length=1,
        max_length=8_192,
        description="User query / instruction",
    )
    payload: dict[str, Any] = Field(
        default_factory=dict,
        description="Supplementary context forwarded verbatim to the agent",
    )
    priority: str = Field(
        default="medium",
        pattern="^(low|medium|high|critical)$",
        description="Queue priority: low | medium | high | critical",
    )
    max_budget_usd: float = Field(
        default=1.0,
        ge=0.0,
        le=100.0,
        description="Maximum allowed spend in USD for this run",
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID for multi-turn conversation continuity",
    )
    stream: bool = Field(
        default=True,
        description="If True, events are pushed via SSE; otherwise the caller polls",
    )

    @field_validator("query", mode="before")
    @classmethod
    def clean_query(cls, v: str) -> str:
        """Strip and normalise whitespace in the query."""
        cleaned = sanitize_input(str(v))
        validate_query(cleaned)
        return cleaned

    @field_validator("agent_type", mode="before")
    @classmethod
    def clean_agent_type(cls, v: str) -> str:
        """Ensure agent_type is lowercased and stripped."""
        return str(v).strip().lower()


class HumanLoopResponse(BaseModel):
    """Body sent by a human reviewer to respond to a human-loop gate."""

    model_config = ConfigDict(extra="forbid")

    approval_id: str = Field(..., description="Approval request identifier (from HumanLoopEvent)")
    approved: bool = Field(..., description="True if the reviewer approved the proposed action")
    user_input: Optional[str] = Field(
        default=None,
        max_length=4_096,
        description="Optional free-text input from the reviewer",
    )


class FeedbackRequest(BaseModel):
    """End-user quality feedback for a completed run."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(..., description="Run identifier being rated")
    rating: int = Field(..., ge=1, le=5, description="Numeric quality score 1 (poor) – 5 (excellent)")
    comment: Optional[str] = Field(
        default=None,
        max_length=2_048,
        description="Optional free-text comment",
    )
