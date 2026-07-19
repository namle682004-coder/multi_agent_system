"""Tracing utilities - Simple tracing functions"""

from contextvars import ContextVar
from .id_generator import generate_trace_id as _gen_trace

_trace_id_var: ContextVar[str] = ContextVar('trace_id', default='unknown')


def generate_trace_id() -> str:
    """Generate a new trace ID"""
    return _gen_trace()


def get_trace_id() -> str:
    """Get current trace ID"""
    return _trace_id_var.get()


def set_trace_id(trace_id: str) -> None:
    """Set current trace ID"""
    _trace_id_var.set(trace_id)


def get_trace_headers() -> dict:
    """Get trace headers for propagation"""
    return {"X-Trace-Id": get_trace_id()}


def start_span(name: str, trace_id: str = None):
    """Start a span"""
    return {"name": name, "trace_id": trace_id or get_trace_id()}


def end_span(span):
    """End a span"""
    if span:
        span["ended"] = True
