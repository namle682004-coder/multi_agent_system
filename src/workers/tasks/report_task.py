"""Report task wrapper."""

from __future__ import annotations

from typing import Any, Dict, Optional


async def run_report_task(task_id: str, query: str, user_id: str = "system", config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {
        "status": "success",
        "task_id": task_id,
        "data": {"answer": f"Report placeholder for: {query}", "agent": "report"},
    }
