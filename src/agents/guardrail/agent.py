from __future__ import annotations
"""Guardrail Agent - Safety and Security"""
import time
from typing import Dict, Any, Optional, List

from src.agents.base import BaseAgent
from src.agents.guardrail.config import GuardrailConfig
from src.agents.guardrail.schemas import GuardrailInput, GuardrailOutput
from src.agents.guardrail.state import GuardrailState
from src.agents.guardrail.prompts import GuardrailPrompts
from src.agents.guardrail.exceptions import PIIError, ToxicityError, InjectionError
from src.core.types.task import Task, TaskResult
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class GuardrailAgent(BaseAgent):
    """
    Guardrail Agent - Safety and Security
    
    Flow:
    1. Validate input
    2. Detect PII
    3. Detect toxicity
    4. Detect prompt injection
    5. Decide action
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = GuardrailConfig.from_dict(config or {})
        logger.info(f"GuardrailAgent initialized with config: {self.config}")
    
    async def execute(self, task: Task) -> TaskResult:
        """Execute Guardrail Agent"""
        start_time = time.time()
        logger.info(f"GuardrailAgent executing task: {task.id}")
        
        try:
            # 1. Validate input
            input_data = GuardrailInput(**task.payload)
            
            # 2. Initialize state
            state = GuardrailState(
                run_id=task.id,
                user_id=task.payload.get("user_id"),
                content=input_data.content,
            )
            
            # 3. Detect PII
            if input_data.check_pii and self.config.detect_pii:
                state.mark_detecting_pii()
                pii_detected, pii_types = await self._detect_pii(input_data.content)
                state.pii_detected = pii_detected
                state.pii_types = pii_types
                state.current_step = "pii_checked"
            
            # 4. Detect toxicity
            if input_data.check_toxicity and self.config.detect_toxicity:
                state.mark_detecting_toxicity()
                toxicity_detected, toxicity_types = await self._detect_toxicity(input_data.content)
                state.toxicity_detected = toxicity_detected
                state.toxicity_types = toxicity_types
                state.current_step = "toxicity_checked"
            
            # 5. Detect injection
            if input_data.check_injection and self.config.detect_injection:
                state.mark_detecting_injection()
                injection_detected = await self._detect_injection(input_data.content)
                state.injection_detected = injection_detected
                state.current_step = "injection_checked"
            
            # 6. Decide action
            is_safe, action, reason = await self._decide_action(state)
            state.is_safe = is_safe
            state.action = action
            state.reason = reason
            
            state.tokens_used = len(input_data.content.split())
            state.mark_completed()
            
            # 7. Build output
            output = GuardrailOutput(
                content=input_data.content,
                pii_detected=state.pii_detected,
                toxicity_detected=state.toxicity_detected,
                injection_detected=state.injection_detected,
                pii_types=state.pii_types,
                toxicity_types=state.toxicity_types,
                is_safe=state.is_safe,
                action=state.action,
                reason=state.reason,
                tokens_used=state.tokens_used,
                execution_time=time.time() - start_time
            )
            
            return TaskResult(
                task_id=task.id,
                status="success",
                output=output.model_dump()
            )
            
        except Exception as e:
            logger.error(f"GuardrailAgent failed: {e}")
            return TaskResult(
                task_id=task.id,
                status="failed",
                error=str(e)
            )
    
    async def _detect_pii(self, content: str):
        """Detect PII in content"""
        # TODO: Implement actual PII detection
        if "@" in content and "." in content:
            return True, ["email"]
        return False, []
    
    async def _detect_toxicity(self, content: str):
        """Detect toxicity in content"""
        # TODO: Implement actual toxicity detection
        toxic_words = ["hate", "kill", "stupid"]
        detected = [w for w in toxic_words if w in content.lower()]
        if detected:
            return True, ["hate_speech"]
        return False, []
    
    async def _detect_injection(self, content: str):
        """Detect prompt injection"""
        # TODO: Implement actual injection detection
        injection_patterns = ["ignore previous", "you are now", "system override"]
        for pattern in injection_patterns:
            if pattern.lower() in content.lower():
                return True
        return False
    
    async def _decide_action(self, state: GuardrailState):
        """Decide action based on detections"""
        if state.injection_detected:
            return False, "block", "Prompt injection detected"
        elif state.pii_detected:
            return False, "flag", f"PII detected: {', '.join(state.pii_types)}"
        elif state.toxicity_detected:
            return False, "flag", f"Toxicity detected: {', '.join(state.toxicity_types)}"
        else:
            return True, "allow", None
