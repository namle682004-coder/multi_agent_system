"""Pydantic v2 schemas for Server-Sent Event (SSE) payloads."""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventType(str, Enum):
    """Exhaustive set of event types emitted over the SSE stream."""

    STEP_START = "step_start"
    STEP_COMPLETE = "step_complete"
    AGENT_THINKING = "agent_thinking"
    AGENT_RESULT = "agent_result"
    STREAM_TOKEN = "stream_token"
    HUMAN_LOOP_REQUEST = "human_loop_request"
    RUN_COMPLETE = "run_complete"
    RUN_ERROR = "run_error"
    HEARTBEAT = "heartbeat"


class BaseEvent(BaseModel):
    """Base class for all SSE events — carries trace metadata."""

    model_config = ConfigDict(populate_by_name=True, use_enum_values=True)

    event_type: EventType = Field(..., description="Discriminator field identifying the event kind")
    run_id: str = Field(..., description="Run identifier this event belongs to")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp when the event was emitted",
    )
    trace_id: str = Field(..., description="Distributed trace identifier for correlating events")

    def to_sse(self) -> str:
        """Serialise the event to an SSE-compatible 'data: ...' line."""
        return f"event: {self.event_type}\ndata: {self.model_dump_json()}\n\n"


class StepStartEvent(BaseEvent):
    """Emitted when an agent step begins execution."""

    event_type: EventType = Field(default=EventType.STEP_START)
    step_name: str = Field(..., description="Name of the step that is starting")
    agent_type: str = Field(..., description="Agent type handling this step")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Arbitrary step metadata")


class StepCompleteEvent(BaseEvent):
    """Emitted when an agent step successfully finishes."""

    event_type: EventType = Field(default=EventType.STEP_COMPLETE)
    step_name: str = Field(..., description="Name of the completed step")
    agent_type: str = Field(..., description="Agent type that handled this step")
    output: str = Field(..., description="Step result / artefact")
    tokens_used: int = Field(..., ge=0, description="Tokens consumed by this step")
    duration_ms: int = Field(..., ge=0, description="Step wall-clock duration in milliseconds")


class AgentThinkingEvent(BaseEvent):
    """Emitted periodically while an agent is reasoning."""

    event_type: EventType = Field(default=EventType.AGENT_THINKING)
    agent_type: str = Field(..., description="Agent type that is thinking")
    current_action: str = Field(..., description="Short description of what the agent is currently doing")
    progress: int = Field(default=0, ge=0, le=100, description="Estimated completion percentage 0–100")

    @field_validator("progress")
    @classmethod
    def clamp_progress(cls, v: int) -> int:
        """Ensure progress stays within [0, 100]."""
        return max(0, min(100, v))


class StreamTokenEvent(BaseEvent):
    """Carries a single streaming token from an LLM."""

    event_type: EventType = Field(default=EventType.STREAM_TOKEN)
    token: str = Field(..., description="The raw token text")
    is_final: bool = Field(default=False, description="True when this is the last token in the stream")


class HumanLoopEvent(BaseEvent):
    """Requests human approval or input before the run can continue."""

    event_type: EventType = Field(default=EventType.HUMAN_LOOP_REQUEST)
    approval_id: str = Field(..., description="Unique identifier for this approval request")
    question: str = Field(..., description="Question or prompt displayed to the human reviewer")
    options: list[str] = Field(default_factory=list, description="Suggested response options (may be empty)")
    timeout_seconds: int = Field(default=300, ge=1, description="Seconds before the request times out")


class RunCompleteEvent(BaseEvent):
    """Emitted once when the entire run finishes successfully."""

    event_type: EventType = Field(default=EventType.RUN_COMPLETE)
    final_output: str = Field(..., description="The final answer / output of the run")
    total_tokens: int = Field(..., ge=0, description="Total tokens consumed across all steps")
    total_cost_usd: float = Field(..., ge=0.0, description="Total cost in USD")
    duration_ms: int = Field(..., ge=0, description="Total wall-clock duration in milliseconds")
    sources: list[dict[str, Any]] = Field(default_factory=list, description="Source references used by the agent")


class RunErrorEvent(BaseEvent):
    """Emitted when the run terminates with an unrecoverable error."""

    event_type: EventType = Field(default=EventType.RUN_ERROR)
    error: str = Field(..., description="Human-readable error message")
    error_code: str = Field(..., description="Machine-readable error code (e.g. 'BUDGET_EXCEEDED')")
    recoverable: bool = Field(..., description="True if the client may safely retry the run")
