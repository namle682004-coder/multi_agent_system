"""Nightly maintenance jobs for the workers package."""

from __future__ import annotations

from typing import Dict, Any


def get_nightly_jobs() -> list[Dict[str, Any]]:
    return [{"name": "health-check", "enabled": True}]


async def run_health_check() -> Dict[str, Any]:
    return {"status": "ok", "job": "health-check"}
