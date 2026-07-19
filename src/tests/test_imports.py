from __future__ import annotations
"""Test that all packages can be imported successfully."""

def test_imports() -> None:
    import src.core
    import src.core.interfaces
    import src.core.types
    import src.core.exceptions
    import src.core.base
    
    import src.utils
    import src.schemas
    
    import src.memory
    import src.streaming
    import src.parallel
    import src.message_bus
    
    import src.router
    import src.planning
    import src.orchestrator
    import src.human_loop
    import src.workers
    import src.gateway
    
    assert True
