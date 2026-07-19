"""ID Generator - Generate trace_id, span_id"""

import uuid
import time
import random


def generate_trace_id() -> str:
    """Generate a trace ID (8 chars)"""
    return str(uuid.uuid4())[:8]


def generate_span_id() -> str:
    """Generate a span ID (8 chars)"""
    return str(uuid.uuid4())[:8]


def generate_run_id() -> str:
    """Generate a run ID with timestamp"""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    random_suffix = ''.join(random.choices('0123456789abcdef', k=4))
    return f"run_{timestamp}_{random_suffix}"


def generate_session_id() -> str:
    """Generate a session ID"""
    return str(uuid.uuid4())[:12]
