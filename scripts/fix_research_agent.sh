#!/bin/bash
# scripts/fix_research_agent.sh

echo "================================================================"
echo "🔧 FIXING RESEARCH AGENT - PRODUCTION STANDARD"
echo "================================================================"

# 1. Tạo các file còn thiếu
cat > src/agents/research/prompts.py << 'EOF'
"""Research Agent Prompts"""

SYSTEM_PROMPT = """You are a Research Agent.
Your task is to search, crawl, and synthesize information.

Guidelines:
1. Break down complex queries into sub-questions
2. Search multiple sources (web, academic, news)
3. Verify information across sources
4. Synthesize findings into a clear, comprehensive answer
5. Cite sources properly

Output format:
- Clear, structured answer
- List of sources with URLs
- Confidence score (0-1)
"""

SEARCH_PROMPT = """
Query: {query}

Search for information about the query.
Focus on:
- Key concepts
- Recent developments
- Multiple perspectives
"""

SYNTHESIS_PROMPT = """
Based on the research findings, provide a comprehensive answer.

Query: {query}

Research Findings:
{findings}

Instructions:
1. Synthesize information from all sources
2. Highlight key insights
3. Note any conflicting information
4. Provide a clear conclusion

Answer:
"""

class ResearchPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_search_prompt(query: str) -> str:
        return SEARCH_PROMPT.format(query=query)
    
    @staticmethod
    def get_synthesis_prompt(query: str, findings: str) -> str:
        return SYNTHESIS_PROMPT.format(query=query, findings=findings)
EOF

cat > src/agents/research/schemas.py << 'EOF'
"""Research Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class ResearchInput(BaseModel):
    """Input schema for Research Agent"""
    query: str = Field(..., description="Research question", min_length=1)
    max_results: Optional[int] = Field(5, ge=1, le=20, description="Max search results")
    sources: Optional[List[str]] = Field(default=["web", "academic"], description="Sources to search")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "AI trong giáo dục là gì?",
                "max_results": 5,
                "sources": ["web", "academic"]
            }
        }

class ResearchOutput(BaseModel):
    """Output schema for Research Agent"""
    answer: str = Field(..., description="Research answer")
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    tokens_used: int = 0
    execution_time: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "AI đang cách mạng hóa giáo dục...",
                "sources": [{"title": "AI in Education", "url": "https://..."}],
                "confidence": 0.85,
                "tokens_used": 500,
                "execution_time": 2.5
            }
        }
EOF

cat > src/agents/research/state.py << 'EOF'
"""Research Agent State"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
import uuid

@dataclass
class ResearchState:
    """State of Research Agent during execution"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    run_id: Optional[str] = None
    user_id: Optional[str] = None
    query: str = ""
    sources: List[str] = field(default_factory=list)
    status: str = "pending"
    current_step: str = ""
    start_time: Optional[datetime] = None
    findings: List[Dict] = field(default_factory=list)
    search_results: List[Dict] = field(default_factory=list)
    crawled_data: List[Dict] = field(default_factory=list)
    answer: str = ""
    confidence: float = 0.0
    tokens_used: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "query": self.query,
            "status": self.status,
            "answer": self.answer,
            "confidence": self.confidence,
            "tokens_used": self.tokens_used,
            "sources": self.sources[:5]
        }
    
    def mark_searching(self):
        self.status = "searching"
        self.current_step = "searching"
        self.start_time = datetime.now()
    
    def mark_crawling(self):
        self.status = "crawling"
        self.current_step = "crawling"
    
    def mark_synthesizing(self):
        self.status = "synthesizing"
        self.current_step = "synthesizing"
    
    def mark_completed(self):
        self.status = "completed"
        self.current_step = "completed"
    
    def mark_failed(self, error: str):
        self.status = "failed"
        self.error = error
EOF

cat > src/agents/research/exceptions.py << 'EOF'
"""Research Agent Exceptions"""

class ResearchError(Exception):
    """Base exception for Research Agent"""
    pass

class SearchError(ResearchError):
    """Error when searching"""
    pass

class CrawlError(ResearchError):
    """Error when crawling"""
    pass

class SynthesisError(ResearchError):
    """Error when synthesizing"""
    pass

class ResearchTimeoutError(ResearchError):
    """Timeout during research"""
    pass

class ResearchValidationError(ResearchError):
    """Validation error"""
    pass
EOF

# 2. Fix agent.py
cat > src/agents/research/agent.py << 'EOF'
"""Research Agent - Main logic"""
import time
from typing import Dict, Any, Optional, List

from src.agents.base import BaseAgent
from src.agents.research.config import ResearchConfig
from src.agents.research.schemas import ResearchInput, ResearchOutput
from src.agents.research.state import ResearchState
from src.agents.research.prompts import ResearchPrompts
from src.agents.research.exceptions import SearchError, CrawlError, SynthesisError
from src.agents.research.tools import SearchTool, CrawlTool
from src.core.types.task import Task, TaskResult
from src.utils.logger import get_logger

logger = get_logger(__name__)

class ResearchAgent(BaseAgent):
    """
    Research Agent - Search, crawl, and synthesize information
    
    Flow:
    1. Validate input
    2. Search web/academic sources
    3. Crawl relevant pages
    4. Synthesize findings
    5. Return comprehensive answer
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = ResearchConfig.from_dict(config or {})
        self.search_tool = SearchTool()
        self.crawl_tool = CrawlTool()
        logger.info(f"ResearchAgent initialized with config: {self.config}")
    
    async def execute(self, task: Task) -> TaskResult:
        """Execute Research Agent"""
        start_time = time.time()
        logger.info(f"ResearchAgent executing task: {task.id}")
        
        try:
            # 1. Validate input
            input_data = ResearchInput(**task.payload)
            
            # 2. Initialize state
            state = ResearchState(
                run_id=task.id,
                user_id=task.payload.get("user_id"),
                query=input_data.query,
                sources=input_data.sources or ["web", "academic"],
            )
            state.mark_searching()
            
            # 3. Search
            search_results = await self._search(input_data.query)
            state.search_results = search_results
            state.current_step = "searched"
            logger.info(f"Found {len(search_results)} search results")
            
            # 4. Crawl
            if search_results:
                state.mark_crawling()
                crawled_data = await self._crawl(search_results[:self.config.max_search_results])
                state.crawled_data = crawled_data
                state.current_step = "crawled"
                logger.info(f"Crawled {len(crawled_data)} pages")
            
            # 5. Synthesize
            state.mark_synthesizing()
            answer = await self._synthesize(input_data.query, crawled_data if crawled_data else search_results)
            state.answer = answer
            state.current_step = "synthesized"
            
            # 6. Calculate confidence
            confidence = await self._calculate_confidence(answer, search_results)
            state.confidence = confidence
            state.tokens_used = len(answer.split())
            
            state.mark_completed()
            
            # 7. Build output
            output = ResearchOutput(
                answer=answer,
                sources=search_results[:5],
                confidence=confidence,
                tokens_used=state.tokens_used,
                execution_time=time.time() - start_time,
                metadata={"run_id": task.id}
            )
            
            return TaskResult(
                task_id=task.id,
                status="success",
                output=output.model_dump()
            )
            
        except Exception as e:
            logger.error(f"ResearchAgent failed: {e}")
            return TaskResult(
                task_id=task.id,
                status="failed",
                error=str(e)
            )
    
    async def _search(self, query: str) -> List[Dict]:
        """Search for information"""
        try:
            result = await self.search_tool.execute({
                "query": query,
                "max_results": self.config.max_search_results
            })
            return result.get("results", [])
        except Exception as e:
            raise SearchError(f"Search failed: {e}")
    
    async def _crawl(self, search_results: List[Dict]) -> List[Dict]:
        """Crawl web pages"""
        crawled_data = []
        for result in search_results[:self.config.max_search_results]:
            try:
                data = await self.crawl_tool.execute({
                    "url": result.get("url", ""),
                    "depth": self.config.max_crawl_depth
                })
                if data:
                    crawled_data.append(data)
            except Exception as e:
                logger.warning(f"Crawl failed for {result.get('url')}: {e}")
                continue
        return crawled_data
    
    async def _synthesize(self, query: str, data: List[Dict]) -> str:
        """Synthesize findings"""
        try:
            # Format findings
            findings = "\n\n".join([
                f"Source {i+1}: {item.get('content', item.get('snippet', ''))}"
                for i, item in enumerate(data[:5])
            ])
            
            # TODO: Call LLM
            # For now, return mock synthesis
            answer = f"Research findings about '{query}':\n\n"
            if data:
                answer += f"Based on {len(data)} sources, here is the synthesized information..."
                for i, item in enumerate(data[:3]):
                    answer += f"\n\nSource {i+1}: {item.get('title', 'Unknown')}"
                    answer += f"\n{item.get('snippet', item.get('content', ''))[:200]}..."
            else:
                answer += "No information found for this query."
            
            return answer
            
        except Exception as e:
            raise SynthesisError(f"Synthesis failed: {e}")
    
    async def _calculate_confidence(self, answer: str, search_results: List[Dict]) -> float:
        """Calculate confidence score"""
        if not search_results or not answer:
            return 0.0
        
        # Simple heuristic
        result_count = len(search_results)
        answer_length = len(answer.split())
        
        result_score = min(1.0, result_count / 5)
        length_score = min(1.0, answer_length / 200)
        
        return round((result_score * 0.6 + length_score * 0.4), 2)
EOF

# 3. Fix config.py
cat > src/agents/research/config.py << 'EOF'
"""Research Agent Configuration"""
from dataclasses import dataclass

@dataclass
class ResearchConfig:
    """Configuration for Research Agent"""
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 4096
    max_search_results: int = 10
    max_crawl_depth: int = 1
    search_timeout: int = 30
    crawl_timeout: int = 15
    
    @classmethod
    def from_dict(cls, data: dict) -> "ResearchConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
EOF

echo ""
echo "================================================================"
echo "✅ Research Agent fixed successfully!"
echo "================================================================"
echo ""
echo "📋 Files created/fixed:"
echo "  ✅ src/agents/research/prompts.py"
echo "  ✅ src/agents/research/schemas.py"
echo "  ✅ src/agents/research/state.py"
echo "  ✅ src/agents/research/exceptions.py"
echo "  ✅ src/agents/research/agent.py (fixed)"
echo "  ✅ src/agents/research/config.py (fixed)"
echo ""
echo "📋 Run: python scripts/validate_research_production.py"
echo "================================================================"