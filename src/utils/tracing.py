"""
Tracing utilities - Trace ID propagation
"""

import uuid
from contextvars import ContextVar
from typing import Optional, Dict, Any

# Context variable for trace_id
_trace_id_var: ContextVar[str] = ContextVar('trace_id', default='unknown')


def generate_trace_id() -> str:
    """Generate a new trace ID"""
    return str(uuid.uuid4())[:8]


def get_trace_id() -> str:
    """Get current trace ID"""
    return _trace_id_var.get()


def set_trace_id(trace_id: str) -> None:
    """Set current trace ID"""
    _trace_id_var.set(trace_id)


def get_trace_headers() -> Dict[str, str]:
    """Get trace headers for propagation"""
    return {"X-Trace-Id": get_trace_id()}


def start_span(name: str, trace_id: Optional[str] = None) -> Dict[str, Any]:
    """Start a new span"""
    return {
        "name": name,
        "trace_id": trace_id or generate_trace_id(),
        "started": True,
        "timestamp": "now"
    }


def end_span(span: Dict[str, Any]) -> None:
    """End a span"""
    if span:
        span["ended"] = True
        span["duration"] = 0.0


def get_trace_context() -> Dict[str, str]:
    """Get full trace context"""
    return {
        "trace_id": get_trace_id(),
        "span_id": str(uuid.uuid4())[:8],
    }
