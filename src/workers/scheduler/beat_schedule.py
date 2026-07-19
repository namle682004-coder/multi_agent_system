"""Beat schedule definitions for the worker scheduler."""

from __future__ import annotations

from typing import Dict, Any


def get_beat_schedule() -> Dict[str, Any]:
    return {
        "nightly-health-check": {
            "task": "workers.scheduler.nightly_jobs.run_health_check",
            "schedule": 60 * 60 * 24,
        }
    }
