"""
DAG Planner - Xây dựng DAG từ intent
"""

from typing import Dict, Any, List, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class DAGPlanner:
    """Xây dựng DAG (Directed Acyclic Graph) từ intent"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    async def build(self, intent: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build DAG from intent"""
        
        # Map intent to DAG
        if intent == "question":
            return self._build_question_dag(context)
        elif intent == "research":
            return self._build_research_dag(context)
        elif intent == "write":
            return self._build_write_dag(context)
        elif intent == "general":
            return self._build_general_dag(context)
        else:
            return self._build_default_dag(context)
    
    def _build_question_dag(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build DAG for question answering"""
        return {
            "name": "question_pipeline",
            "steps": [
                {
                    "id": "rag_retrieve",
                    "agent": "rag",
                    "action": "retrieve",
                    "depends_on": []
                },
                {
                    "id": "rag_generate",
                    "agent": "rag",
                    "action": "generate",
                    "depends_on": ["rag_retrieve"]
                },
                {
                    "id": "guardrail_check",
                    "agent": "guardrail",
                    "action": "check",
                    "depends_on": ["rag_generate"]
                }
            ]
        }
    
    def _build_research_dag(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build DAG for research"""
        return {
            "name": "research_pipeline",
            "steps": [
                {
                    "id": "research_search",
                    "agent": "research",
                    "action": "search",
                    "depends_on": []
                },
                {
                    "id": "research_crawl",
                    "agent": "research",
                    "action": "crawl",
                    "depends_on": ["research_search"]
                },
                {
                    "id": "research_synthesize",
                    "agent": "research",
                    "action": "synthesize",
                    "depends_on": ["research_crawl"]
                },
                {
                    "id": "guardrail_check",
                    "agent": "guardrail",
                    "action": "check",
                    "depends_on": ["research_synthesize"]
                }
            ]
        }
    
    def _build_write_dag(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build DAG for writing"""
        return {
            "name": "write_pipeline",
            "steps": [
                {
                    "id": "writer_outline",
                    "agent": "writer",
                    "action": "outline",
                    "depends_on": []
                },
                {
                    "id": "writer_write",
                    "agent": "writer",
                    "action": "write",
                    "depends_on": ["writer_outline"]
                },
                {
                    "id": "editor_edit",
                    "agent": "editor",
                    "action": "edit",
                    "depends_on": ["writer_write"]
                },
                {
                    "id": "evaluator_score",
                    "agent": "evaluator",
                    "action": "score",
                    "depends_on": ["editor_edit"]
                },
                {
                    "id": "critic_reflect",
                    "agent": "critic",
                    "action": "reflect",
                    "depends_on": ["evaluator_score"]
                },
                {
                    "id": "guardrail_check",
                    "agent": "guardrail",
                    "action": "check",
                    "depends_on": ["critic_reflect"]
                }
            ]
        }
    
    def _build_general_dag(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build DAG for general requests"""
        return {
            "name": "general_pipeline",
            "steps": [
                {
                    "id": "intent_confirm",
                    "agent": "intent",
                    "action": "confirm",
                    "depends_on": []
                },
                {
                    "id": "rag_generate",
                    "agent": "rag",
                    "action": "generate",
                    "depends_on": ["intent_confirm"]
                },
                {
                    "id": "guardrail_check",
                    "agent": "guardrail",
                    "action": "check",
                    "depends_on": ["rag_generate"]
                }
            ]
        }
    
    def _build_default_dag(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build default DAG"""
        return {
            "name": "default_pipeline",
            "steps": [
                {
                    "id": "rag_generate",
                    "agent": "rag",
                    "action": "generate",
                    "depends_on": []
                },
                {
                    "id": "guardrail_check",
                    "agent": "guardrail",
                    "action": "check",
                    "depends_on": ["rag_generate"]
                }
            ]
        }
    
    def validate(self, dag: Dict[str, Any]) -> bool:
        """Validate DAG structure"""
        if not dag:
            return False
        
        if "steps" not in dag:
            return False
        
        if not dag["steps"]:
            return False
        
        # Check each step has required fields
        for step in dag["steps"]:
            if "id" not in step or "agent" not in step:
                return False
        
        return True
