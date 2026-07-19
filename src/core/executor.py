"""
Executor - Thực thi các step trong DAG
"""

from typing import Dict, Any, List, Optional
import asyncio
from src.core.interfaces.agent import IAgent, AgentResult
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class Executor:
    """Execute DAG steps with agents"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._results: Dict[str, Any] = {}
    
    async def execute_step(
        self,
        step: Dict[str, Any],
        agents: Dict[str, IAgent],
        context: Optional[Dict[str, Any]] = None
    ) -> AgentResult:
        """Execute a single step"""
        agent_name = step.get("agent")
        agent = agents.get(agent_name)
        
        if not agent:
            return AgentResult(
                status="failed",
                error=f"Agent '{agent_name}' not found"
            )
        
        try:
            result = await agent.execute(context or {})
            return result
        except Exception as e:
            logger.error(f"Step execution failed: {e}")
            return AgentResult(
                status="failed",
                error=str(e)
            )
    
    async def execute_parallel(
        self,
        steps: List[Dict[str, Any]],
        agents: Dict[str, IAgent],
        context: Optional[Dict[str, Any]] = None
    ) -> List[AgentResult]:
        """Execute multiple steps in parallel"""
        tasks = []
        for step in steps:
            task = self.execute_step(step, agents, context)
            tasks.append(task)
        
        return await asyncio.gather(*tasks)
    
    async def execute_sequential(
        self,
        steps: List[Dict[str, Any]],
        agents: Dict[str, IAgent],
        context: Optional[Dict[str, Any]] = None
    ) -> List[AgentResult]:
        """Execute multiple steps sequentially"""
        results = []
        for step in steps:
            result = await self.execute_step(step, agents, context)
            results.append(result)
            if result.is_failed():
                break
        return results
