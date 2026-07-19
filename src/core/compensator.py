"""Saga compensation for rolling back failed DAG plans."""
from __future__ import annotations

from typing import Any, Awaitable, Callable

from loguru import logger

from src.core.types.context import ExecutionContext

CompensationFn = Callable[[ExecutionContext, Any], Awaitable[None]]


class Compensator:
    """Manages undo/compensation actions for failed workflows (Saga pattern)."""
    
    def __init__(self) -> None:
        self._compensations: dict[str, CompensationFn] = {}
        
    def register_compensation(self, step_name: str, fn: CompensationFn) -> None:
        """Register an undo function for a step."""
        self._compensations[step_name] = fn
        
    async def compensate(
        self, 
        failed_step: str, 
        completed_steps: list[str], 
        context: ExecutionContext
    ) -> None:
        """Run compensation functions in reverse order."""
        logger.info(f"Initiating compensation due to failure at {failed_step}")
        
        # Reverse order
        for step in reversed(completed_steps):
            if step in self._compensations:
                logger.info(f"Compensating step: {step}")
                try:
                    await self._compensations[step](context, None)
                except Exception as e:
                    logger.error(f"Failed to compensate step {step}: {e}")
            else:
                logger.debug(f"No compensation registered for step: {step}")
