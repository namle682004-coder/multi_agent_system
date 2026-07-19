"""Orchestrator - Multi-Agent Workflow"""

import uuid
from typing import Dict, Any, List
from src.router.classifier import IntentClassifier
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class Orchestrator:
    """Multi-Agent Orchestrator"""
    
    def __init__(self):
        self.classifier = IntentClassifier()
        self.agents: Dict[str, Any] = {}
        self._run_id = None
        logger.info("Multi-Agent Orchestrator initialized")
    
    def register_agent(self, name: str, agent: Any) -> None:
        """Register an agent"""
        self.agents[name] = agent
        logger.info(f"Registered agent: {name}")
    
    def get_agent(self, name: str) -> Any:
        """Get registered agent"""
        return self.agents.get(name)
    
    def list_agents(self) -> List[str]:
        """List all registered agents"""
        return list(self.agents.keys())
    
    async def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Run multi-agent workflow"""
        run_id = f"run_{uuid.uuid4().hex[:8]}"
        message = task.get("message", "")
        user_id = task.get("user_id", "anonymous")
        
        logger.info(f"Starting multi-agent workflow: {run_id}")
        logger.info(f"Available agents: {self.list_agents()}")
        
        # 1. Classify intent
        intent_result = await self.classifier.classify(message)
        intent = intent_result.get("intent", "general")
        logger.info(f"Intent classified: {intent}")
        
        # 2. Run workflow based on intent
        if intent == "write":
            result = await self._run_write_workflow(message)
        elif intent == "question":
            result = await self._run_question_workflow(message)
        elif intent == "research":
            result = await self._run_research_workflow(message)
        else:
            result = await self._run_general_workflow(message)
        
        # 3. Return response
        return {
            "run_id": run_id,
            "output": result.get("output", "No output"),
            "intent": intent,
            "confidence": intent_result.get("confidence", 0.5),
            "steps": result.get("steps", []),
            "step_count": len(result.get("steps", []))
        }
    
    async def _run_write_workflow(self, message: str) -> Dict[str, Any]:
        """Write workflow: Research → Writer → Editor → Evaluator → Critic"""
        logger.info("Running WRITE workflow")
        steps = []
        output = ""
        
        # Step 1: Research
        if "research" in self.agents:
            logger.info("  Step 1: Research Agent")
            research_result = await self.agents["research"].execute({"query": message})
            steps.append({"agent": "research", "status": "completed"})
            research_findings = research_result.get("findings", "No findings")
            logger.info(f"    Research done: {len(research_findings)} chars")
        else:
            research_findings = "No research agent available"
            steps.append({"agent": "research", "status": "skipped"})
        
        # Step 2: Writer
        if "writer" in self.agents:
            logger.info("  Step 2: Writer Agent")
            writer_result = await self.agents["writer"].execute({
                "topic": message,
                "research": {"findings": research_findings}
            })
            steps.append({"agent": "writer", "status": "completed"})
            content = writer_result.get("content", "No content")
            logger.info(f"    Writer done: {len(content)} chars")
        else:
            content = "No writer agent available"
            steps.append({"agent": "writer", "status": "skipped"})
        
        # Step 3: Editor
        if "editor" in self.agents:
            logger.info("  Step 3: Editor Agent")
            editor_result = await self.agents["editor"].execute({"content": content})
            steps.append({"agent": "editor", "status": "completed"})
            content = editor_result.get("content", content)
            logger.info(f"    Editor done: {len(content)} chars")
        else:
            steps.append({"agent": "editor", "status": "skipped"})
        
        # Step 4: Evaluator
        score = 0.5
        if "evaluator" in self.agents:
            logger.info("  Step 4: Evaluator Agent")
            evaluator_result = await self.agents["evaluator"].execute({"content": content})
            steps.append({"agent": "evaluator", "status": "completed", "score": evaluator_result.get("score", 0.5)})
            score = evaluator_result.get("score", 0.5)
            logger.info(f"    Evaluator score: {score}")
        else:
            steps.append({"agent": "evaluator", "status": "skipped"})
        
        # Step 5: Critic
        approved = False
        if "critic" in self.agents:
            logger.info("  Step 5: Critic Agent")
            critic_result = await self.agents["critic"].execute({
                "content": content,
                "score": score
            })
            steps.append({"agent": "critic", "status": "completed", "approved": critic_result.get("approved", False)})
            approved = critic_result.get("approved", False)
            logger.info(f"    Critic approved: {approved}")
        else:
            steps.append({"agent": "critic", "status": "skipped"})
        
        # Final output
        output = content
        if approved:
            output += "\n\n✅ Approved by Critic Agent"
        else:
            output += f"\n\n⚠️ Score: {score:.2f} - Needs improvement"
        
        return {"output": output, "steps": steps}
    
    async def _run_question_workflow(self, message: str) -> Dict[str, Any]:
        """Question workflow: Research only"""
        logger.info("Running QUESTION workflow")
        steps = []
        
        if "research" in self.agents:
            logger.info("  Step 1: Research Agent")
            research_result = await self.agents["research"].execute({"query": message})
            steps.append({"agent": "research", "status": "completed"})
            output = research_result.get("findings", "No findings")
        else:
            output = "No research agent available"
            steps.append({"agent": "research", "status": "skipped"})
        
        return {"output": output, "steps": steps}
    
    async def _run_research_workflow(self, message: str) -> Dict[str, Any]:
        """Research workflow: Research → Writer"""
        logger.info("Running RESEARCH workflow")
        steps = []
        
        # Step 1: Research
        if "research" in self.agents:
            logger.info("  Step 1: Research Agent")
            research_result = await self.agents["research"].execute({"query": message})
            steps.append({"agent": "research", "status": "completed"})
            research_findings = research_result.get("findings", "No findings")
        else:
            research_findings = "No research agent available"
            steps.append({"agent": "research", "status": "skipped"})
        
        # Step 2: Writer
        if "writer" in self.agents:
            logger.info("  Step 2: Writer Agent")
            writer_result = await self.agents["writer"].execute({
                "topic": message,
                "research": {"findings": research_findings}
            })
            steps.append({"agent": "writer", "status": "completed"})
            output = writer_result.get("content", "No content")
        else:
            output = research_findings
            steps.append({"agent": "writer", "status": "skipped"})
        
        return {"output": output, "steps": steps}
    
    async def _run_general_workflow(self, message: str) -> Dict[str, Any]:
        """General workflow: Research only"""
        logger.info("Running GENERAL workflow")
        steps = []
        
        if "research" in self.agents:
            logger.info("  Step 1: Research Agent")
            research_result = await self.agents["research"].execute({"query": message})
            steps.append({"agent": "research", "status": "completed"})
            output = research_result.get("findings", "No findings")
        else:
            output = f"Processed: {message}"
            steps.append({"agent": "research", "status": "skipped"})
        
        return {"output": output, "steps": steps}
