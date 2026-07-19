"""Evaluation task wrapper."""

from __future__ import annotations

from typing import Any, Dict, Optional


async def run_eval_task(task_id: str, query: str, user_id: str = "system", config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    from ..executors.eval_executor import EvalExecutor

    executor = EvalExecutor()
    return await executor.execute(task_id=task_id, query=query, user_id=user_id, config=config)
