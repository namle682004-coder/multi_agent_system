"""Shared constants for orchestrator"""

from enum import Enum


class AgentType(str, Enum):
    RAG = "rag"
    RESEARCH = "research"
    CODING = "coding"
    DATA = "data"
    WORKFLOW = "workflow"
    MEETING = "meeting"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ExecutionMode(str, Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HYBRID = "hybrid"


# Default timeouts (seconds)
DEFAULT_TASK_TIMEOUT = 300
DEFAULT_LLM_TIMEOUT = 60
DEFAULT_RETRY_DELAY = 5
MAX_RETRIES = 3

# Token limits
MAX_TOKENS_PER_TASK = 100000
MAX_TOKENS_PER_SESSION = 500000
WARNING_TOKENS_THRESHOLD = 0.8  # 80% of limit

# Cost limits (USD)
MAX_COST_PER_TASK = 10.0
MAX_COST_PER_SESSION = 50.0
WARNING_COST_THRESHOLD = 0.7  # 70% of limit

# Agent capabilities
AGENT_CAPABILITIES = {
    AgentType.RAG: [
        "document_indexing",
        "document_qna",
        "knowledge_management",
        "citation_generation",
        "hybrid_search",
    ],
    AgentType.RESEARCH: [
        "web_search",
        "academic_search",
        "report_generation",
        "fact_checking",
        "source_citation",
    ],
    AgentType.CODING: [
        "code_generation",
        "code_review",
        "bug_fixing",
        "test_generation",
        "refactoring",
    ],
    AgentType.DATA: [
        "data_analysis",
        "visualization",
        "statistical_analysis",
        "forecasting",
        "anomaly_detection",
    ],
    AgentType.WORKFLOW: [
        "trigger_detection",
        "action_execution",
        "automation",
        "integration",
        "monitoring",
    ],
    AgentType.MEETING: [
        "transcription",
        "summarization",
        "action_item_extraction",
        "sentiment_analysis",
        "topic_segmentation",
    ],
}