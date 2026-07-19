"""Dependencies for FastAPI routes."""
from __future__ import annotations

from fastapi import Request

from src.core.orchestrator import MainOrchestrator
from src.core.dag_planner import DAGPlanner
from src.core.dag_runner import DAGRunner
from src.core.revision_policy import RevisionPolicy
from src.router.classifier import IntentClassifier
from src.services.streamer import event_streamer

# In a real application, these would be initialized at startup and attached to app.state
# or managed via a dependency injection framework.
# For simplicity, we create globals here.

_classifier = IntentClassifier()
_planner = DAGPlanner(_classifier)
# Assuming mock runner here, in real code it takes parallel_executor and streamer
_runner = DAGRunner(None, None, event_streamer)  # type: ignore
_revision_policy = RevisionPolicy()

_orchestrator = MainOrchestrator(
    classifier=_classifier,
    planner=_planner,
    runner=_runner,
    streamer=event_streamer,
    revision_policy=_revision_policy
)


def get_orchestrator(request: Request) -> MainOrchestrator:
    """Get the MainOrchestrator instance."""
    return _orchestrator
