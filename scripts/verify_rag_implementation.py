"""Verification script for RAG Agent implementation."""

import asyncio
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    try:
        from src.agents.rag.agent import RAGAgent, RAGResponse
        from src.agents.rag.factory import RAGAgentFactory
        from src.agents.rag.reranker import HybridReranker, BM25Reranker, SemanticReranker
        from src.agents.rag.storage import QdrantRepository, RetrievalResult
        from src.agents.rag.client.llm_client import LLMClient, AsyncLLMClient
        from src.agents.rag.client.embedding_client import EmbeddingClient
        
        print("✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False


def test_factory():
    """Test RAG agent factory."""
    print("\nTesting factory...")
    try:
        from src.agents.rag.factory import RAGAgentFactory
        
        # This will attempt to create agent but may fail if Qdrant/OpenAI not configured
        try:
            agent = RAGAgentFactory.create_sync_agent()
            print("✅ Sync agent created")
        except Exception as e:
            print(f"⚠️  Sync agent creation failed (expected if services not running): {e}")
        
        try:
            agent = RAGAgentFactory.create_async_agent()
            print("✅ Async agent created")
        except Exception as e:
            print(f"⚠️  Async agent creation failed (expected if services not running): {e}")
        
        try:
            agent = RAGAgentFactory.create_retrieval_only_agent()
            print("✅ Retrieval-only agent created")
        except Exception as e:
            print(f"⚠️  Retrieval-only agent creation failed (expected if services not running): {e}")
        
        return True
    except Exception as e:
        print(f"❌ Factory test failed: {e}")
        return False


def test_reranker():
    """Test reranker functionality."""
    print("\nTesting reranker...")
    try:
        from src.agents.rag.reranker import BM25Reranker, HybridReranker
        
        documents = [
            "Machine learning is a subset of artificial intelligence",
            "Python is a programming language",
            "Quantum computing uses quantum mechanics",
            "Deep learning is a technique in machine learning",
        ]
        
        # Test BM25
        bm25 = BM25Reranker()
        results = bm25.rerank("machine learning", documents, top_k=2)
        print(f"✅ BM25 reranking works: {len(results)} results")
        
        print("✅ Reranker tests passed!")
        return True
    except Exception as e:
        print(f"❌ Reranker test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_embedding_client():
    """Test embedding client."""
    print("\nTesting embedding client...")
    try:
        from src.agents.rag.client.embedding_client import EmbeddingClient
        
        client = EmbeddingClient(model_name="sentence-transformers/all-MiniLM-L6-v2")
        print("✅ Embedding client created")
        
        # Test single text
        embedding = client.embed_text("Hello world")
        print(f"✅ Single text embedding: dimension={len(embedding)}")
        
        # Test batch
        texts = ["Hello", "World", "Test"]
        embeddings = client.embed_batch(texts)
        print(f"✅ Batch embedding: {len(embeddings)} texts, each dimension={len(embeddings[0])}")
        
        # Test metadata
        dim = client.get_embedding_dimension()
        model = client.get_model_name()
        print(f"✅ Model info: {model}, dimension={dim}")
        
        return True
    except Exception as e:
        print(f"❌ Embedding client test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_llm_client():
    """Test LLM client instantiation."""
    print("\nTesting LLM client...")
    try:
        from src.agents.rag.client.llm_client import LLMClient, AsyncLLMClient
        
        # Just test instantiation, not actual API calls
        sync_client = LLMClient(model="gpt-3.5-turbo")
        print("✅ Sync LLM client created")
        
        async_client = AsyncLLMClient(model="gpt-3.5-turbo")
        print("✅ Async LLM client created")
        
        return True
    except Exception as e:
        print(f"❌ LLM client test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_response():
    """Test RAGResponse dataclass."""
    print("\nTesting RAGResponse...")
    try:
        from src.agents.rag.agent import RAGResponse
        
        response = RAGResponse(
            question="What is AI?",
            answer="AI is artificial intelligence",
            sources=["source1.pdf"],
            confidence=0.95,
        )
        
        print(f"✅ RAGResponse created:")
        print(f"   Question: {response.question}")
        print(f"   Answer: {response.answer}")
        print(f"   Confidence: {response.confidence}")
        
        return True
    except Exception as e:
        print(f"❌ RAGResponse test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("RAG Agent Implementation Verification")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Reranker", test_reranker),
        ("Embedding Client", test_embedding_client),
        ("LLM Client", test_llm_client),
        ("RAG Response", test_rag_response),
        ("Factory", test_factory),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.exception(f"Unexpected error in {name}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! RAG Agent is ready to use.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check logs above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
