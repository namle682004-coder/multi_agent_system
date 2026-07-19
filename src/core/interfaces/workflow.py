"""Workflow interfaces — IWorkflow, IWorkflowStep, StepResult."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    SKIPPED = "skipped"
    FAILED = "failed"


@dataclass
class StepResult:
    """Result of a single workflow step."""

    step_name: str
    status: StepStatus
    output: Optional[Any] = None
    error: Optional[str] = None
    duration_ms: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def success(self) -> bool:
        return self.status == StepStatus.DONE


class IWorkflowStep(ABC):
    """Abstract single step in a workflow."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique step name."""

    @abstractmethod
    async def execute(self, context: Any) -> StepResult:
        """Run this step. context is ExecutionContext."""

    async def should_skip(self, context: Any) -> bool:
        """Return True to skip this step. Override for conditional logic."""
        return False

    async def on_error(self, error: Exception, context: Any) -> Optional[StepResult]:
        """Called on error. Return StepResult to recover, None to propagate."""
        return None


class IWorkflow(ABC):
    """Abstract workflow — ordered sequence of steps."""

    @abstractmethod
    def add_step(self, step: IWorkflowStep) -> "IWorkflow":
        """Add a step to the workflow. Returns self for chaining."""

    @abstractmethod
    async def run(self, context: Any) -> list[StepResult]:
        """Execute all steps and return ordered list of results."""

    @abstractmethod
    def get_status(self) -> dict[str, Any]:
        """Return current workflow status."""
