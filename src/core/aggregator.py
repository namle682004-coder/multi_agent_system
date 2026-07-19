"""Result Aggregator."""
from __future__ import annotations

from typing import Any

from src.core.types.result import AgentResult, AggregatedResult, ResultStatus


class ResultAggregator:
    """Combines multiple AgentResults into a final AggregatedResult."""
    
    def aggregate(
        self, 
        run_id: str, 
        results: list[AgentResult], 
        metadata: dict[str, Any] | None = None
    ) -> AggregatedResult:
        """Combine outputs from multiple agents."""
        
        aggregated = AggregatedResult(run_id=run_id)
        
        # Priority mapping for determining final output
        # Higher number = higher priority
        priority_map = {
            "writer": 100,
            "editor": 90,
            "rag": 50,
            "research": 40,
            "data": 40,
            "evaluator": 30,
            "general": 10,
        }
        
        best_output = ""
        best_priority = -1
        
        for result in results:
            aggregated.add_result(result)
            
            # Simple heuristic for picking final output
            if result.success and result.output:
                priority = priority_map.get(result.agent_type, 0)
                if priority > best_priority:
                    best_priority = priority
                    best_output = result.output
                    
        aggregated.final_output = best_output
        if metadata:
            aggregated.metadata = metadata
            
        return aggregated


class Aggregator:
    def aggregate(self):
        pass