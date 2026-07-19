"""Tracer - OpenTelemetry tracing wrapper"""

import time
from typing import Optional, Dict, Any
from contextvars import ContextVar
from .id_generator import generate_span_id, generate_trace_id as _gen_trace

# Context variables
_current_trace_id: ContextVar[str] = ContextVar('trace_id', default='unknown')
_current_span_id: ContextVar[str] = ContextVar('span_id', default='unknown')


class Tracer:
    """Simple tracer for distributed tracing"""
    
    def __init__(self, service_name: str = "agent-service"):
        self.service_name = service_name
        self._spans: Dict[str, Dict] = {}
    
    def start_span(self, name: str, trace_id: Optional[str] = None) -> Dict[str, Any]:
        """Start a new span"""
        trace_id = trace_id or _current_trace_id.get()
        if trace_id == 'unknown':
            trace_id = _gen_trace()
            _current_trace_id.set(trace_id)
        
        span_id = generate_span_id()
        span = {
            "span_id": span_id,
            "trace_id": trace_id,
            "name": name,
            "start_time": time.time(),
            "end_time": None,
            "duration": None,
            "attributes": {},
            "status": "ok",
        }
        
        self._spans[span_id] = span
        _current_span_id.set(span_id)
        
        return span
    
    def end_span(self, span: Dict[str, Any]) -> None:
        """End a span"""
        if span:
            span["end_time"] = time.time()
            span["duration"] = span["end_time"] - span["start_time"]
    
    def add_attribute(self, span: Dict[str, Any], key: str, value: Any) -> None:
        """Add attribute to span"""
        if span:
            span["attributes"][key] = value
    
    def get_current_trace_id(self) -> str:
        """Get current trace ID"""
        return _current_trace_id.get()
    
    def get_current_span_id(self) -> str:
        """Get current span ID"""
        return _current_span_id.get()


# Singleton tracer
_tracer = Tracer()


def get_tracer() -> Tracer:
    """Get global tracer instance"""
    return _tracer
