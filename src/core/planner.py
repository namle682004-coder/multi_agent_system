"""DAG Planner — builds execution plans from intents."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from src.core.types.context import ExecutionContext
from src.router.classifier import IntentClassifier
from src.router.models import AgentIntent, IntentClassification


@dataclass
class DAGNode:
    """A single node (step) in the DAG plan."""
    id: str
    agent_type: str
    dependencies: list[str] = field(default_factory=list)
    payload: dict[str, Any] = field(default_factory=dict)
    can_run_parallel: bool = False


class DAGPlan:
    """Directed Acyclic Graph representing the execution plan."""
    
    def __init__(self) -> None:
        self.nodes: dict[str, DAGNode] = {}
        self.completed_nodes: set[str] = set()
        self.failed_nodes: dict[str, str] = {}
        
    def add_node(self, node: DAGNode) -> None:
        self.nodes[node.id] = node
        
    def get_runnable(self) -> list[DAGNode]:
        """Return nodes whose dependencies are met and haven't run yet."""
        runnable = []
        for node in self.nodes.values():
            if node.id in self.completed_nodes or node.id in self.failed_nodes:
                continue
            # Check if all dependencies are completed
            if all(dep in self.completed_nodes for dep in node.dependencies):
                runnable.append(node)
        return runnable
        
    def mark_complete(self, node_id: str) -> None:
        self.completed_nodes.add(node_id)
        
    def mark_failed(self, node_id: str, error: str) -> None:
        self.failed_nodes[node_id] = error
        
    def is_complete(self) -> bool:
        return len(self.completed_nodes) + len(self.failed_nodes) == len(self.nodes)
        
    def get_execution_order(self) -> list[list[DAGNode]]:
        """Return topological sort grouped by parallel stages."""
        # This is a simple implementation for now, assuming well-formed DAG
        stages = []
        visited = set()
        
        while len(visited) < len(self.nodes):
            stage = []
            for node in self.nodes.values():
                if node.id not in visited:
                    if all(dep in visited for dep in node.dependencies):
                        stage.append(node)
            
            if not stage:
                # Cycle detected
                logger.error("Cycle detected in DAG plan")
                break
                
            for node in stage:
                visited.add(node.id)
                
            stages.append(stage)
            
        return stages


class DAGPlanner:
    """Builds DAG plans based on intent classification."""
    
    def __init__(self, classifier: IntentClassifier) -> None:
        self.classifier = classifier
        
    async def build_plan(
        self, 
        context: ExecutionContext, 
        classification: IntentClassification
    ) -> DAGPlan:
        """Build execution plan based on primary intent."""
        
        intent = classification.primary_intent
        
        if intent == AgentIntent.RESEARCH:
            return self._build_research_plan(context)
        elif intent == AgentIntent.RAG:
            return self._build_rag_plan(context)
        elif intent == AgentIntent.WRITER:
            return self._build_writer_plan(context)
        elif intent == AgentIntent.DATA:
            return self._build_single_node_plan(context, "data")
        elif intent == AgentIntent.EDITOR:
            return self._build_single_node_plan(context, "editor")
        elif intent == AgentIntent.EVALUATOR:
            return self._build_single_node_plan(context, "evaluator")
        elif intent == AgentIntent.INGESTION:
            return self._build_single_node_plan(context, "ingestion")
        else:
            return self._build_single_node_plan(context, "general")
            
    def _build_single_node_plan(self, context: ExecutionContext, agent_type: str) -> DAGPlan:
        plan = DAGPlan()
        node = DAGNode(
            id=f"{agent_type}_1",
            agent_type=agent_type,
            payload={"query": context.query}
        )
        plan.add_node(node)
        return plan
        
    def _build_rag_plan(self, context: ExecutionContext) -> DAGPlan:
        return self._build_single_node_plan(context, "rag")
        
    def _build_research_plan(self, context: ExecutionContext) -> DAGPlan:
        """Research -> Writer pipeline."""
        plan = DAGPlan()
        
        research_node = DAGNode(
            id="research_1",
            agent_type="research",
            payload={"query": context.query}
        )
        
        writer_node = DAGNode(
            id="writer_1",
            agent_type="writer",
            dependencies=["research_1"],
            payload={"query": context.query}
        )
        
        plan.add_node(research_node)
        plan.add_node(writer_node)
        return plan

    def _build_writer_plan(self, context: ExecutionContext) -> DAGPlan:
        """Writer -> Editor pipeline."""
        plan = DAGPlan()
        
        writer_node = DAGNode(
            id="writer_1",
            agent_type="writer",
            payload={"query": context.query}
        )
        
        editor_node = DAGNode(
            id="editor_1",
            agent_type="editor",
            dependencies=["writer_1"],
            payload={"query": context.query}
        )
        
        plan.add_node(writer_node)
        plan.add_node(editor_node)
        return plan


class Planner:
    def build_plan(self):
        pass