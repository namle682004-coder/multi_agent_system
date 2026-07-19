"""
DAG Runner - Execute DAG steps
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class DAGRunner:
    """Execute DAG (Directed Acyclic Graph) steps"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._executed_steps: List[Dict[str, Any]] = []
        self._step_results: Dict[str, Any] = {}
    
    async def run(self, dag: Dict[str, Any], agents: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a DAG
        
        Args:
            dag: DAG definition with steps
            agents: Dictionary of available agents
            
        Returns:
            Dictionary with step results
        """
        logger.info(f"Running DAG: {dag.get('name', 'unnamed')}")
        
        steps = dag.get("steps", [])
        if not steps:
            logger.warning("No steps in DAG")
            return {}
        
        # Execute steps in order
        for step in steps:
            step_id = step.get("id")
            agent_name = step.get("agent")
            action = step.get("action", "execute")
            depends_on = step.get("depends_on", [])
            
            # Check dependencies
            if not self._dependencies_met(depends_on):
                logger.warning(f"Step {step_id} dependencies not met: {depends_on}")
                continue
            
            # Get agent
            agent = agents.get(agent_name)
            if not agent:
                logger.error(f"Agent '{agent_name}' not found")
                continue
            
            # Execute step
            try:
                logger.info(f"Executing step: {step_id} (agent: {agent_name})")
                start_time = datetime.now()
                
                # Prepare context
                context = {
                    "step_id": step_id,
                    "action": action,
                    "depends_on": depends_on,
                    "previous_results": self._step_results
                }
                
                # Execute agent
                result = await agent.execute(context)
                
                elapsed = (datetime.now() - start_time).total_seconds()
                
                # Store result
                self._step_results[step_id] = {
                    "result": result,
                    "status": "completed",
                    "elapsed": elapsed
                }
                
                self._executed_steps.append({
                    "step_id": step_id,
                    "agent": agent_name,
                    "status": "completed",
                    "elapsed": elapsed
                })
                
                logger.info(f"Step {step_id} completed in {elapsed:.2f}s")
                
            except Exception as e:
                logger.error(f"Step {step_id} failed: {e}")
                self._step_results[step_id] = {
                    "error": str(e),
                    "status": "failed"
                }
                self._executed_steps.append({
                    "step_id": step_id,
                    "agent": agent_name,
                    "status": "failed",
                    "error": str(e)
                })
                
                # Decide whether to continue or stop
                if not self.config.get("continue_on_error", False):
                    break
        
        # Build final result
        return {
            "dag_name": dag.get("name", "unnamed"),
            "steps_executed": len(self._executed_steps),
            "results": self._step_results,
            "executed_steps": self._executed_steps
        }
    
    def _dependencies_met(self, depends_on: List[str]) -> bool:
        """Check if all dependencies are met"""
        for dep in depends_on:
            if dep not in self._step_results:
                return False
            if self._step_results[dep].get("status") == "failed":
                return False
        return True
    
    def get_step_result(self, step_id: str) -> Optional[Dict[str, Any]]:
        """Get result of a specific step"""
        return self._step_results.get(step_id)
    
    def get_executed_steps(self) -> List[Dict[str, Any]]:
        """Get list of executed steps"""
        return self._executed_steps
    
    def reset(self) -> None:
        """Reset runner state"""
        self._executed_steps = []
        self._step_results = {}
    
    async def execute_single_step(
        self,
        step: Dict[str, Any],
        agents: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute a single step independently"""
        agent_name = step.get("agent")
        agent = agents.get(agent_name)
        
        if not agent:
            return {"error": f"Agent '{agent_name}' not found", "status": "failed"}
        
        try:
            result = await agent.execute(context or {})
            return {"result": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e), "status": "failed"}
