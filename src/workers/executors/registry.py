from __future__ import annotations
from typing import Dict, Optional
from .base import BaseExecutor


class ExecutorRegistry:
    _registry: Dict[str, BaseExecutor] = {}

    @classmethod
    def register(cls, agent_type: str, executor: BaseExecutor):
        cls._registry[agent_type] = executor

    @classmethod
    def get(cls, agent_type: str) -> Optional[BaseExecutor]:
        return cls._registry.get(agent_type)

    @classmethod
    def load_defaults(cls):
        from .coding_executor import CodingExecutor
        from .data_executor import DataExecutor
        from .eval_executor import EvalExecutor
        from .meeting_executor import MeetingExecutor
        from .rag_executor import RAGExecutor
        from .research_executor import ResearchExecutor
        from .workflow_executor import WorkflowExecutor

        cls.register("coding", CodingExecutor())
        cls.register("data", DataExecutor())
        cls.register("eval", EvalExecutor())
        cls.register("meeting", MeetingExecutor())
        cls.register("rag", RAGExecutor())
        cls.register("research", ResearchExecutor())
        cls.register("workflow", WorkflowExecutor())
        cls.register("general", RAGExecutor())
