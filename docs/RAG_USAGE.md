# RAG Agent Usage Guide

## Overview

The RAG (Retrieval-Augmented Generation) Agent implements a complete pipeline:

1. **Retrieve**: Get relevant documents from Qdrant vector store
2. **Rerank**: Score documents using hybrid (semantic + BM25) scoring
3. **Generate**: Create answers using LLM with retrieved context
4. **Evaluate**: Optional self-evaluation of answer quality

## Quick Start

### Basic Usage (Synchronous)

```python
from src.agents.rag.factory import RAGAgentFactory

# Create agent
agent = RAGAgentFactory.create_sync_agent()

# Query
response = agent.query("What is RAG?")

print(f"Question: {response.question}")
print(f"Answer: {response.answer}")
print(f"Confidence: {response.confidence:.2f}")
print(f"Sources: {response.sources}")
```

### Async Usage

```python
import asyncio
from src.agents.rag.factory import RAGAgentFactory

async def main():
    agent = RAGAgentFactory.create_async_agent()
    response = await agent.query_async("What is RAG?")
    print(response.answer)

asyncio.run(main())
```

### Retrieval Only

```python
from src.agents.rag.factory import RAGAgentFactory

agent = RAGAgentFactory.create_retrieval_only_agent()

# Get top-5 documents for a query
documents = agent.retrieve_only("machine learning basics", top_k=5)

for doc in documents:
    print(doc)
    print("---")
```

### Re-ranking Only

```python
from src.agents.rag.factory import RAGAgentFactory

agent = RAGAgentFactory.create_sync_agent()

# Rerank custom documents
documents = [
    "Document about machine learning",
    "Document about neural networks",
    "Document about cooking recipes",
]

reranked = agent.rerank_only("machine learning", documents)

for doc in reranked:
    print(doc)
```

## Advanced Configuration

### Custom Settings

```python
from src.agents.rag.factory import RAGAgentFactory
from src.agents.rag.core.config import Settings

settings = Settings(
    qdrant_url="http://qdrant:6333",
    collection_name="my_documents",
    embedding_model_name="sentence-transformers/all-mpnet-base-v2",
    top_k=10,
    max_context_tokens=2000,
)

agent = RAGAgentFactory.create_sync_agent(
    settings=settings,
    llm_model="gpt-4",  # Use GPT-4 instead of 3.5-turbo
    reranker_type="hybrid",
    semantic_weight=0.7,  # More weight on semantic similarity
)

response = agent.query("My question")
```

### Custom Reranker Types

```python
from src.agents.rag.factory import RAGAgentFactory

# Hybrid (semantic + BM25)
agent = RAGAgentFactory.create_sync_agent(
    reranker_type="hybrid",
    semantic_weight=0.6,
)

# BM25 only (faster, less semantic)
agent = RAGAgentFactory.create_sync_agent(
    reranker_type="bm25",
)

# Semantic only (slower, more semantic)
agent = RAGAgentFactory.create_sync_agent(
    reranker_type="semantic",
)
```

## Response Structure

```python
@dataclass
class RAGResponse:
    question: str                      # Original question
    answer: str                        # Generated answer
    sources: list[str]                # List of document sources
    confidence: float                 # Confidence score (0-1)
    retrieved_documents: list[str]    # All retrieved documents
    reranked_documents: list[str]     # Top-k reranked documents
    metadata: dict                    # Additional metadata
        - retrieved_count: int        # Number of documents retrieved
        - reranked_count: int         # Number of documents reranked
        - top_reranked_score: float   # Score of top reranked document
```

## Integration with FastAPI

```python
from fastapi import FastAPI, HTTPException
from src.agents.rag.factory import RAGAgentFactory
from pydantic import BaseModel

app = FastAPI()

# Initialize agent
agent = RAGAgentFactory.create_sync_agent()

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5

class QueryResponse(BaseModel):
    answer: str
    confidence: float
    sources: list[str]

@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    try:
        response = agent.query(request.question, top_k=request.top_k)
        return QueryResponse(
            answer=response.answer,
            confidence=response.confidence,
            sources=response.sources,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
async def status_endpoint():
    return agent.get_status()
```

## Integration with Orchestrator

```python
# In src/orchestrator/task_router/agent_selector.py
from src.agents.rag.factory import RAGAgentFactory

class AgentSelector:
    def __init__(self):
        self.rag_agent = RAGAgentFactory.create_sync_agent()

    def select_and_execute(self, task):
        if task.agent_type == "RAG":
            return self.rag_agent.query(task.description)
```

## Performance Considerations

### Memory Usage

- Each embedding model is cached (default: all-MiniLM-L6-v2 = ~80MB)
- Qdrant client maintains connection pool
- Consider running in separate process for large deployments

### Latency

- Retrieval: ~50-100ms (depending on collection size)
- Reranking: ~20-50ms (for top-k documents)
- Generation: ~500-2000ms (depends on LLM response time)
- **Total: ~600-2150ms typical**

### Scaling

- Retrieval scales with collection size: O(vector_dim \* log(n))
- Reranking scales with number of documents: O(k) where k ≤ top_k
- Consider batch processing for multiple queries

## Monitoring and Logging

```python
import logging

# Enable debug logging
logging.getLogger("src.agents.rag").setLevel(logging.DEBUG)

agent = RAGAgentFactory.create_sync_agent()
response = agent.query("What is AI?")

# Logs will show:
# - Retrieved documents count
# - Reranked documents count
# - Generation process
# - Confidence scores
```

## Error Handling

```python
from src.agents.rag.factory import RAGAgentFactory

agent = RAGAgentFactory.create_sync_agent()

try:
    response = agent.query("My question")

    # Check if retrieval was successful
    if not response.retrieved_documents:
        print("No documents found")

    # Check confidence
    if response.confidence < 0.3:
        print("Low confidence answer - may not be reliable")

    print(response.answer)

except Exception as e:
    print(f"Error: {e}")
    # Fallback to simpler retrieval
    documents = agent.retrieve_only("My question")
    for doc in documents:
        print(doc)
```

## Evaluation

```python
from src.agents.rag.eval.metrics import RAGMetrics

# Create evaluator
evaluator = RAGMetrics()

response = agent.query("What is machine learning?")

# Evaluate
scores = evaluator.evaluate(
    question=response.question,
    answer=response.answer,
    context="\n".join(response.reranked_documents),
)

print(f"Faithfulness: {scores['faithfulness']:.2f}")
print(f"Relevance: {scores['relevance']:.2f}")
print(f"Hallucination: {scores['hallucination']:.2f}")
```

## Troubleshooting

### No documents retrieved

- Check if Qdrant is running: `curl http://localhost:6333/health`
- Verify collection exists: `agent.get_status()`
- Check query text - may need preprocessing

### Low confidence scores

- Might indicate documents don't match query well
- Try different embedding model
- Add query expansion/decomposition

### Slow generation

- Check OpenAI API rate limits
- Consider using faster model (gpt-3.5-turbo vs gpt-4)
- Batch requests if possible

### Hallucination in responses

- Reduce context size (max_context_tokens)
- Use more aggressive reranking
- Add confidence threshold filtering
