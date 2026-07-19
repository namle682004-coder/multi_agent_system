#!/usr/bin/env python3
# scripts/refactor_agent.py
"""
AI Agent Refactor - Tự động tái cấu trúc dự án theo migration map
Chạy: python scripts/refactor_agent.py
"""

import os
import re
import shutil
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import subprocess
import sys


class RefactorAgent:
    """AI Agent tự động refactor toàn bộ dự án"""
    
    def __init__(self, root_dir: str = "."):
        self.root = Path(root_dir).resolve()
        self.src = self.root / "src"
        self.issues = []
        self.files_processed = 0
        self.files_updated = 0
        self.files_moved = 0
        
        print(f"📂 Root: {self.root}")
        print(f"📂 Src: {self.src}")
        
        # Load migration mapping
        self.mapping = self._load_mapping()
    
    def _load_mapping(self) -> Dict:
        """Load migration mapping"""
        return {
            # 1. NEW DIRECTORIES TO CREATE
            "new_dirs": [
                "core",
                "services",
                "domain/chat",
                "domain/agent",
                "domain/memory",
                "infrastructure/clients",
                "infrastructure/repositories",
                "infrastructure/storage",
                "observability",
                "prompts",
                "prompts/templates",
                "config",
                "adapters/llm",
                "adapters/vector_db",
                "adapters/cache",
                "gateway/routes/v1",
                "gateway/middleware",
                "gateway/environments",
                "scripts/migration",
            ],
            
            # 2. FILE MOVES: (source, target)
            "moves": [
                # Core
                ("orchestrator/orchestrator.py", "core/orchestrator.py"),
                ("orchestrator/dispatcher.py", "core/dispatcher.py"),
                ("orchestrator/aggregator.py", "core/aggregator.py"),
                ("planning/dag_planner.py", "core/planner.py"),
                ("planning/dag_runner.py", "core/executor.py"),
                ("planning/dag_executor.py", "core/executor.py"),
                ("planning/revision_policy.py", "core/revision_policy.py"),
                ("parallel/executor.py", "core/parallel_executor.py"),
                ("parallel/pool.py", "core/parallel_pool.py"),
                ("parallel/semaphore.py", "core/parallel_semaphore.py"),
                ("message_bus/redis_backend.py", "core/message_bus_redis.py"),
                ("message_bus/rabbitmq_backend.py", "core/message_bus_rabbitmq.py"),
                ("message_bus/memory_backend.py", "core/message_bus_memory.py"),
                
                # Services (Business Logic)
                ("orchestrator/cost_control/budget_manager.py", "services/cost_service.py"),
                ("orchestrator/cost_control/token_limiter.py", "services/token_service.py"),
                ("orchestrator/cost_control/token_estimator.py", "services/token_estimator.py"),
                ("agents/guardrail/agent.py", "services/guardrail_service.py"),
                ("human_loop/approval.py", "services/human_loop_service.py"),
                ("human_loop/policy.py", "services/human_loop_policy.py"),
                ("human_loop/timeout.py", "services/human_loop_timeout.py"),
                ("streaming/sse.py", "services/stream_service.py"),
                ("streaming/streamer.py", "services/streamer_service.py"),
                ("gateway/routes/runs.py", "services/run_service.py"),
                ("router/classifier.py", "services/intent_service.py"),
                ("memory/manager.py", "services/memory_service.py"),
                
                # Infrastructure
                ("clients/llm_client.py", "infrastructure/clients/llm_client.py"),
                ("clients/embedding_client.py", "infrastructure/clients/embedding_client.py"),
                ("clients/vector_client.py", "infrastructure/clients/vector_client.py"),
                ("memory/backends/redis_backend.py", "infrastructure/storage/redis_backend.py"),
                ("memory/backends/sqlite_backend.py", "infrastructure/storage/sqlite_backend.py"),
                ("memory/backends/qdrant_backend.py", "infrastructure/storage/qdrant_backend.py"),
                ("memory/compaction.py", "infrastructure/storage/compaction.py"),
                
                # Agents (giữ nguyên, chỉ thêm base)
                ("core/base/base_agent.py", "agents/base.py"),
                ("core/base/base_memory.py", "agents/base_memory.py"),
                ("core/base/base_worker.py", "agents/base_worker.py"),
                
                # Observability
                ("utils/logger.py", "observability/logger.py"),
                ("utils/tracing.py", "observability/tracer.py"),
                ("gateway/middleware/prometheus.py", "observability/metrics.py"),
                ("utils/metrics.py", "observability/metrics.py"),
                
                # Prompts
                ("router/prompts.py", "prompts/router.py"),
                ("agents/rag/prompts.py", "prompts/rag.py"),
                ("agents/research/prompts.py", "prompts/research.py"),
                ("agents/writer/prompts.py", "prompts/writer.py"),
                ("agents/editor/prompts.py", "prompts/editor.py"),
                ("agents/evaluator/prompts.py", "prompts/evaluator.py"),
                ("agents/critic/prompts.py", "prompts/critic.py"),
                
                # Gateway
                ("gateway/app.py", "gateway/app.py"),  # Giữ nguyên
                ("gateway/routes/health.py", "gateway/routes/v1/health.py"),
                ("gateway/routes/runs.py", "gateway/routes/v1/chat.py"),
                ("gateway/websocket/sse_stream.py", "gateway/routes/v1/stream.py"),
                ("gateway/middleware/auth_middleware.py", "gateway/middleware/auth.py"),
                ("gateway/middleware/rate_limit.py", "gateway/middleware/rate_limit.py"),
                ("gateway/middleware/logging.py", "gateway/middleware/logging.py"),
                ("gateway/auth/api_key.py", "gateway/middleware/auth.py"),
                ("gateway/auth/rbac.py", "gateway/middleware/rbac.py"),
                
                # Config
                ("gateway/config.py", "config/gateway.py"),
                ("router/config.py", "config/router.py"),
                
                # Utils
                ("utils/retry.py", "utils/retry.py"),
                ("utils/circuit_breaker.py", "utils/circuit_breaker.py"),
                ("utils/id_generator.py", "utils/id_generator.py"),
                ("utils/serializer.py", "utils/serializer.py"),
                ("utils/validator.py", "utils/validator.py"),
            ],
            
            # 3. IMPORT REPLACEMENTS (regex pattern -> replacement)
            "imports": {
                # Core imports
                r"from src\.orchestrator\.": "from src.core.",
                r"import src\.orchestrator\.": "import src.core.",
                r"from src\.planning\.": "from src.core.",
                r"import src\.planning\.": "import src.core.",
                r"from src\.parallel\.": "from src.core.",
                r"import src\.parallel\.": "import src.core.",
                r"from src\.message_bus\.": "from src.core.",
                r"import src\.message_bus\.": "import src.core.",
                
                # Infrastructure imports
                r"from src\.clients\.": "from src.infrastructure.clients.",
                r"import src\.clients\.": "import src.infrastructure.clients.",
                r"from src\.memory\.backends\.": "from src.infrastructure.storage.",
                r"import src\.memory\.backends\.": "import src.infrastructure.storage.",
                
                # Services imports
                r"from src\.orchestrator\.cost_control\.": "from src.services.",
                r"import src\.orchestrator\.cost_control\.": "import src.services.",
                r"from src\.agents\.guardrail\.": "from src.services.",
                r"from src\.human_loop\.": "from src.services.",
                r"from src\.streaming\.": "from src.services.",
                
                # Observability imports
                r"from src\.utils\.logger": "from src.observability.logger",
                r"import src\.utils\.logger": "import src.observability.logger",
                r"from src\.utils\.tracing": "from src.observability.tracer",
                r"import src\.utils\.tracing": "import src.observability.tracer",
                r"from src\.gateway\.middleware\.prometheus": "from src.observability.metrics",
                r"import src\.gateway\.middleware\.prometheus": "import src.observability.metrics",
                
                # Prompts imports
                r"from src\.agents\.(\w+)\.prompts": "from src.prompts.\\1",
                r"import src\.agents\.(\w+)\.prompts": "import src.prompts.\\1",
                r"from src\.router\.prompts": "from src.prompts.router",
                r"import src\.router\.prompts": "import src.prompts.router",
                
                # Gateway imports
                r"from src\.gateway\.routes\.health": "from src.gateway.routes.v1.health",
                r"from src\.gateway\.websocket\.sse_stream": "from src.gateway.routes.v1.stream",
                r"from src\.gateway\.auth\.api_key": "from src.gateway.middleware.auth",
                r"from src\.gateway\.auth\.rbac": "from src.gateway.middleware.rbac",
                
                # Config imports
                r"from src\.gateway\.config": "from src.config.gateway",
                r"from src\.router\.config": "from src.config.router",
                r"import src\.gateway\.config": "import src.config.gateway",
                r"import src\.router\.config": "import src.config.router",
            },
            
            # 4. FILES TO DELETE (legacy)
            "files_to_delete": [
                "gateway/main.py",  # Dual entry
                "orchestrator/planner/",  # Duplicate planner
                "orchestrator/supervisor/",  # Duplicate supervisor
                "orchestrator/task_router/",  # Duplicate router
                "agents/rag/core/orchestrator.py",  # Duplicate orchestrator
                "gateway/services/",  # Empty reference
                "gateway/proxy/",  # Legacy proxy
                "gateway/websocket/",  # Moved to routes/v1
                "core/base/",  # Moved to agents/base.py
            ],
            
            # 5. FILES TO CREATE (new)
            "files_to_create": {
                "src/main.py": """#!/usr/bin/env python3
\"\"\"Entry point for Multi-Agent Platform\"\"\"
import os
import uvicorn
from src.gateway.app import create_app

ENV = os.getenv("ENV", "development")
app = create_app(ENV)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=(ENV == "development"),
    )
""",
                "src/gateway/routes/v1/__init__.py": """from .chat import router as chat_router
from .stream import router as stream_router
from .health import router as health_router

__all__ = ["chat_router", "stream_router", "health_router"]
""",
                "src/gateway/routes/v1/metrics.py": """from fastapi import APIRouter, Response
from src.observability.metrics import registry

router = APIRouter(prefix="/v1", tags=["metrics"])

@router.get("/metrics")
async def metrics():
    \"\"\"Prometheus metrics endpoint\"\"\"
    return Response(registry.render(), media_type="text/plain")
""",
                "src/gateway/environments/__init__.py": """from .base import BaseGatewayConfig
from .development import DevelopmentGatewayConfig
from .staging import StagingGatewayConfig
from .production import ProductionGatewayConfig

__all__ = [
    "BaseGatewayConfig",
    "DevelopmentGatewayConfig",
    "StagingGatewayConfig",
    "ProductionGatewayConfig",
]
""",
                "src/gateway/environments/base.py": """from pydantic_settings import BaseSettings
from typing import Optional

class BaseGatewayConfig(BaseSettings):
    \"\"\"Base config for all environments\"\"\"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False
    log_level: str = "INFO"
    rate_limit_per_minute: int = 60
    
    llm_model: str = "gpt-4"
    llm_temperature: float = 0.7
    
    db_url: Optional[str] = None
    redis_url: Optional[str] = None
    qdrant_url: Optional[str] = None
    
    enable_streaming: bool = True
    enable_human_loop: bool = False
    
    class Config:
        env_file = ".env"
        env_prefix = "GATEWAY_"
""",
                "src/gateway/environments/development.py": """from .base import BaseGatewayConfig

class DevelopmentGatewayConfig(BaseGatewayConfig):
    debug: bool = True
    log_level: str = "DEBUG"
    rate_limit_per_minute: int = 1000
    enable_human_loop: bool = True
    llm_model: str = "ollama/llama2"
    db_url: str = "sqlite:///./data/dev.db"
""",
                "src/gateway/environments/staging.py": """from .base import BaseGatewayConfig

class StagingGatewayConfig(BaseGatewayConfig):
    debug: bool = True
    log_level: str = "DEBUG"
    rate_limit_per_minute: int = 200
    enable_human_loop: bool = True
    llm_model: str = "gpt-3.5-turbo"
    db_url: str = "postgresql://user:pass@staging-db:5432/agent"
""",
                "src/gateway/environments/production.py": """from .base import BaseGatewayConfig

class ProductionGatewayConfig(BaseGatewayConfig):
    debug: bool = False
    log_level: str = "WARNING"
    rate_limit_per_minute: int = 50
    enable_human_loop: bool = False
    llm_model: str = "gpt-4"
    db_url: str = "postgresql://user:pass@prod-db:5432/agent"
""",
                "src/core/__init__.py": """from .orchestrator import Orchestrator
from .planner import Planner
from .executor import Executor
from .dispatcher import Dispatcher
from .aggregator import Aggregator
from .presenter import Presenter

__all__ = [
    "Orchestrator",
    "Planner", 
    "Executor",
    "Dispatcher",
    "Aggregator",
    "Presenter",
]
""",
                "src/core/presenter.py": """\"\"\"Presenter - Format response for different clients\"\"\"
from typing import Dict, Any

class Presenter:
    \"\"\"Format response for different output formats\"\"\"
    
    @staticmethod
    def to_json(data: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"Format as JSON\"\"\"
        return data
    
    @staticmethod
    def to_sse(data: Dict[str, Any]) -> str:
        \"\"\"Format as SSE event\"\"\"
        return f"data: {json.dumps(data)}\\n\\n"
    
    @staticmethod
    def to_ws(data: Dict[str, Any]) -> str:
        \"\"\"Format as WebSocket message\"\"\"
        return json.dumps(data)
""",
                "src/services/__init__.py": """from .chat_service import ChatService
from .stream_service import StreamService
from .cost_service import CostService
from .guardrail_service import GuardrailService
from .human_loop_service import HumanLoopService

__all__ = [
    "ChatService",
    "StreamService",
    "CostService",
    "GuardrailService",
    "HumanLoopService",
]
""",
                "src/services/chat_service.py": """\"\"\"Chat Service - Business logic for chat\"\"\"
from src.core.orchestrator import Orchestrator

class ChatService:
    \"\"\"Chat service - orchestrates the entire chat flow\"\"\"
    
    def __init__(self):
        self.orchestrator = Orchestrator()
    
    async def process(self, message: str, user_id: str) -> dict:
        \"\"\"Process user message\"\"\"
        return await self.orchestrator.run({
            "message": message,
            "user_id": user_id
        })
""",
                "src/observability/__init__.py": """from .logger import get_logger
from .tracer import Tracer
from .metrics import MetricsCollector

__all__ = ["get_logger", "Tracer", "MetricsCollector"]
""",
                "src/config/__init__.py": """from .settings import Settings
from .gateway import GatewayConfig
from .router import RouterConfig

__all__ = ["Settings", "GatewayConfig", "RouterConfig"]
""",
                "src/config/settings.py": """\"\"\"Global settings\"\"\"
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    \"\"\"Global application settings\"\"\"
    app_name: str = "Multi-Agent Platform"
    version: str = "1.0.0"
    debug: bool = False
    
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
""",
                "src/adapters/__init__.py": """\"\"\"Adapters for external services\"\"\"
""",
            },
            
            # 6. REPLACE IN FILE CONTENT (file_pattern -> replacements)
            "file_content_replacements": {
                "**/gateway/app.py": [
                    (r"from gateway.config import", "from src.config.gateway import"),
                    (r"from gateway.routes.health import", "from src.gateway.routes.v1.health import"),
                    (r"from gateway.routes.runs import", "from src.gateway.routes.v1.chat import"),
                ],
                "**/gateway/dependencies.py": [
                    (r"from orchestrator.orchestrator import", "from src.core.orchestrator import"),
                    (r"from orchestrator.dispatcher import", "from src.core.dispatcher import"),
                    (r"from orchestrator.aggregator import", "from src.core.aggregator import"),
                ],
            },
        }
    
    def run(self):
        """Chạy toàn bộ refactor"""
        print("\n" + "="*60)
        print("🤖 AI AGENT REFACTOR")
        print("="*60)
        
        self._create_dirs()
        self._move_files()
        self._update_imports()
        self._create_new_files()
        self._delete_legacy_files()
        self._replace_file_content()
        self._generate_report()
        
        print("\n" + "="*60)
        print("✅ REFACTOR COMPLETE!")
        print(f"📁 Files moved: {self.files_moved}")
        print(f"📝 Files updated: {self.files_updated}")
        print(f"⚠️ Issues: {len(self.issues)}")
        print("="*60)
        
        if self.issues:
            print("\n⚠️ ISSUES FOUND:")
            for issue in self.issues:
                print(f"  - {issue}")
    
    def _create_dirs(self):
        """Tạo cấu trúc thư mục mới"""
        print("\n📁 Creating directories...")
        for dir_path in self.mapping["new_dirs"]:
            target = self.src / dir_path
            target.mkdir(parents=True, exist_ok=True)
            init_file = target / "__init__.py"
            if not init_file.exists():
                init_file.touch()
            print(f"  ✅ Created: {dir_path}")
    
    def _move_files(self):
        """Di chuyển file theo mapping"""
        print("\n📦 Moving files...")
        for src, dst in self.mapping["moves"]:
            src_path = self.src / src
            dst_path = self.src / dst
            
            if not src_path.exists():
                self.issues.append(f"Source not found: {src}")
                continue
            
            # Create target directory
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Move
            try:
                shutil.move(str(src_path), str(dst_path))
                self.files_moved += 1
                print(f"  ✅ Moved: {src} → {dst}")
            except Exception as e:
                self.issues.append(f"Move failed: {src} → {dst} ({e})")
    
    def _update_imports(self):
        """Cập nhật imports trong tất cả file .py"""
        print("\n✏️ Updating imports...")
        
        all_py_files = list(self.src.rglob("*.py"))
        total = len(all_py_files)
        updated = 0
        
        for file in all_py_files:
            if "__pycache__" in str(file):
                continue
            
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = content
                for pattern, replacement in self.mapping["imports"].items():
                    new_content = re.sub(pattern, replacement, new_content)
                
                if content != new_content:
                    with open(file, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    updated += 1
                    print(f"  ✅ Updated: {file.relative_to(self.src)}")
            
            except Exception as e:
                self.issues.append(f"Import update failed: {file} ({e})")
        
        self.files_updated = updated
        print(f"  📊 Updated {updated}/{total} files")
    
    def _create_new_files(self):
        """Tạo các file mới"""
        print("\n📄 Creating new files...")
        
        for file_path, content in self.mapping["files_to_create"].items():
            target = self.root / file_path
            target.parent.mkdir(parents=True, exist_ok=True)
            
            if not target.exists():
                with open(target, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  ✅ Created: {file_path}")
            else:
                print(f"  ⏭️ Skipped (exists): {file_path}")
    
    def _delete_legacy_files(self):
        """Xóa các file legacy"""
        print("\n🗑️ Deleting legacy files...")
        
        for path in self.mapping["files_to_delete"]:
            target = self.src / path
            if target.exists():
                if target.is_dir():
                    shutil.rmtree(target)
                    print(f"  ✅ Deleted: {path}/")
                else:
                    target.unlink()
                    print(f"  ✅ Deleted: {path}")
            else:
                print(f"  ⏭️ Not found: {path}")
    
    def _replace_file_content(self):
        """Thay thế nội dung trong file cụ thể"""
        print("\n🔧 Replacing file content...")
        
        for pattern, replacements in self.mapping["file_content_replacements"].items():
            for file_path in self.src.glob(pattern):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    new_content = content
                    for old, new in replacements:
                        new_content = re.sub(old, new, new_content)
                    
                    if content != new_content:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        print(f"  ✅ Updated: {file_path.relative_to(self.src)}")
                
                except Exception as e:
                    self.issues.append(f"File content replace failed: {file_path} ({e})")
    
    def _generate_report(self):
        """Tạo báo cáo"""
        print("\n📊 Generating report...")
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "root": str(self.root),
            "files_moved": self.files_moved,
            "files_updated": self.files_updated,
            "issues": self.issues,
            "structure": self._get_structure()
        }
        
        report_path = self.root / "REFACTOR_REPORT.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"  ✅ Report saved: {report_path}")
    
    def _get_structure(self) -> Dict:
        """Lấy cấu trúc thư mục hiện tại"""
        structure = {}
        for item in self.src.iterdir():
            if item.is_dir() and not item.name.startswith("__"):
                structure[item.name] = {
                    "files": len(list(item.rglob("*.py"))),
                    "subdirs": len([d for d in item.iterdir() if d.is_dir()])
                }
        return structure


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Agent Refactor")
    parser.add_argument("--root", default=".", help="Root directory of project")
    parser.add_argument("--dry-run", action="store_true", help="Dry run (no changes)")
    args = parser.parse_args()
    
    if args.dry_run:
        print("⚠️ DRY RUN MODE - No changes will be made")
        # Just show what would be done
        agent = RefactorAgent(args.root)
        print("\n📋 Migration Plan:")
        print(f"  - New directories: {len(agent.mapping['new_dirs'])}")
        print(f"  - File moves: {len(agent.mapping['moves'])}")
        print(f"  - Import replacements: {len(agent.mapping['imports'])}")
        print(f"  - Files to delete: {len(agent.mapping['files_to_delete'])}")
        print(f"  - Files to create: {len(agent.mapping['files_to_create'])}")
        return
    
    agent = RefactorAgent(args.root)
    agent.run()


if __name__ == "__main__":
    main()