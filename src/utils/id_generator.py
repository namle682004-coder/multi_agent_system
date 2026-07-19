"""ID generators — prefixed, human-readable unique IDs."""
from __future__ import annotations

import uuid


def _short_uuid() -> str:
    return uuid.uuid4().hex[:12]


def generate_run_id() -> str:
    """run_abc123def456 — identifies a full orchestration run."""
    return f"run_{_short_uuid()}"


def generate_task_id() -> str:
    """task_abc123def456 — identifies a single agent task within a run."""
    return f"task_{_short_uuid()}"


def generate_trace_id() -> str:
    """trace_abc123def456 — distributed tracing ID."""
    return f"trace_{_short_uuid()}"


def generate_approval_id() -> str:
    """appr_abc123def456 — human-in-the-loop approval request."""
    return f"appr_{_short_uuid()}"


def generate_span_id() -> str:
    """span_abc123 — individual span within a trace."""
    return f"span_{uuid.uuid4().hex[:8]}"
