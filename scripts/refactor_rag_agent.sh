#!/bin/bash
# scripts/refactor_rag_agent.sh

echo "🔧 Refactoring RAG Agent..."

# 1. Tạo cấu trúc mới
mkdir -p src/agents/rag/tools

# 2. Di chuyển các file cần giữ
mv src/agents/rag/config.py src/agents/rag/config.py.bak 2>/dev/null
mv src/agents/rag/agent.py src/agents/rag/agent.py.bak 2>/dev/null
mv src/agents/rag/prompts.py src/agents/rag/prompts.py.bak 2>/dev/null
mv src/agents/rag/schemas.py src/agents/rag/schemas.py.bak 2>/dev/null
mv src/agents/rag/state.py src/agents/rag/state.py.bak 2>/dev/null
mv src/agents/rag/exceptions.py src/agents/rag/exceptions.py.bak 2>/dev/null
mv src/agents/rag/reranker.py src/agents/rag/tools/reranker.py 2>/dev/null

# 3. Xóa các folder không cần
rm -rf src/agents/rag/api
rm -rf src/agents/rag/client
rm -rf src/agents/rag/core
rm -rf src/agents/rag/services
rm -rf src/agents/rag/storage
rm -rf src/agents/rag/workers
rm -f src/agents/rag/Dockerfile
rm -f src/agents/rag/factory.py
rm -f src/agents/rag/main.py
rm -f src/agents/rag/models.py

# 4. Tạo __init__.py cho tools
touch src/agents/rag/tools/__init__.py

echo "✅ RAG Agent refactored!"
echo "📋 Structure:"
echo "  src/agents/rag/"
echo "  ├── __init__.py"
echo "  ├── agent.py"
echo "  ├── config.py"
echo "  ├── prompts.py"
echo "  ├── schemas.py"
echo "  ├── state.py"
echo "  ├── exceptions.py"
echo "  └── tools/"
echo "      ├── __init__.py"
echo "      ├── retriever.py"
echo "      └── reranker.py"