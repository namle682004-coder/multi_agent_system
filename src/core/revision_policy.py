"""
Revision Policy - Manage revision limits
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class RevisionResult:
    """Result of revision check"""
    should_revise: bool
    reason: str = ""
    max_revisions: int = 3
    current_revision: int = 0


class RevisionPolicy:
    """Policy for handling revisions"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._revision_counts: Dict[str, int] = {}
        self._max_revisions = self.config.get("max_revisions", 3)
    
    def should_revise(self, run_id: str, quality_score: float) -> RevisionResult:
        """
        Determine if revision is needed
        
        Args:
            run_id: Run ID
            quality_score: Quality score (0.0 - 1.0)
            
        Returns:
            RevisionResult with decision
        """
        # Get current revision count
        current = self._revision_counts.get(run_id, 0)
        
        # Check if max revisions reached
        if current >= self._max_revisions:
            return RevisionResult(
                should_revise=False,
                reason=f"Max revisions ({self._max_revisions}) reached",
                max_revisions=self._max_revisions,
                current_revision=current
            )
        
        # Check if quality is below threshold
        threshold = self.config.get("quality_threshold", 0.7)
        if quality_score < threshold:
            return RevisionResult(
                should_revise=True,
                reason=f"Quality score {quality_score} below threshold {threshold}",
                max_revisions=self._max_revisions,
                current_revision=current
            )
        
        return RevisionResult(
            should_revise=False,
            reason=f"Quality score {quality_score} meets threshold",
            max_revisions=self._max_revisions,
            current_revision=current
        )
    
    def increment_revision(self, run_id: str) -> int:
        """Increment revision count for a run"""
        current = self._revision_counts.get(run_id, 0) + 1
        self._revision_counts[run_id] = current
        logger.info(f"Revision {current}/{self._max_revisions} for run {run_id}")
        return current
    
    def reset_revision(self, run_id: str) -> None:
        """Reset revision count for a run"""
        if run_id in self._revision_counts:
            del self._revision_counts[run_id]
            logger.info(f"Revision count reset for run {run_id}")
    
    def get_revision_count(self, run_id: str) -> int:
        """Get current revision count"""
        return self._revision_counts.get(run_id, 0)
    
    def get_status(self, run_id: str, quality_score: float) -> Dict[str, Any]:
        """Get full revision status"""
        result = self.should_revise(run_id, quality_score)
        return {
            "run_id": run_id,
            "should_revise": result.should_revise,
            "reason": result.reason,
            "current_revision": result.current_revision,
            "max_revisions": result.max_revisions,
            "quality_score": quality_score
        }
