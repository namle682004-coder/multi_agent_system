"""Guardrail models"""
from pydantic import BaseModel
from typing import List

class GuardrailResult(BaseModel):
    safe: bool
    reason: str = ""
    violations: List[str] = []
