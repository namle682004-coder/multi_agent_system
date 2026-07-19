#!/usr/bin/env python3
# scripts/fix_all_imports.py
"""
Tự động fix tất cả import trong src/
Chạy: python scripts/fix_all_imports.py
"""

import os
import re
import sys
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple


class ImportFixer:
    """Tự động fix imports"""
    
    # Mapping: pattern -> replacement
    FIXES = {
        # __future__ imports
        r"from __future__ import annotations": "from __future__ import annotations",
        
        # Base imports
        r"from src\.agents\.base_agent import": "from src.agents.base import",
        r"from src\.core\.base_agent import": "from src.agents.base import",
        
        # Tool imports
        r"from src\.agents\.base_tool import": "from src.agents.base_tool import",
        r"from src\.core\.base_tool import": "from src.agents.base_tool import",
        
        # Memory imports
        r"from src\.core\.interfaces\.memory import": "from src.core.interfaces.memory import",
        r"from src\.memory\.interfaces import": "from src.core.interfaces.memory import",
        
        # Logger imports
        r"from src\.utils\.logger import": "from src.shared.utils.logger import",
        r"from src\.shared\.utils\.logger import": "from src.shared.utils.logger import",
        r"import loguru": "from src.shared.utils.logger import get_logger",
        
        # Exceptions
        r"from src\.core\.exceptions import": "from src.shared.exceptions import",
        r"from src\.shared\.exceptions import": "from src.shared.exceptions import",
        
        # Rate limiter
        r"from src\.utils\.rate_limiter import": "from src.shared.utils.rate_limiter import",
        
        # Idempotency
        r"from src\.utils\.idempotency import": "from src.shared.utils.idempotency import",
        
        # Metrics
        r"from src\.utils\.metrics import": "from src.observability.metrics import",
        
        # Tracing
        r"from src\.utils\.tracing import": "from src.observability.tracing import",
        
        # Retry
        r"from src\.utils\.retry import": "from src.shared.utils.retry import",
        
        # Circuit breaker
        r"from src\.utils\.circuit_breaker import": "from src.shared.utils.circuit_breaker import",
        
        # Agent base
        r"from src\.core\.base\.base_agent import": "from src.agents.base import",
        r"from src\.agents\.base_agent import": "from src.agents.base import",
        
        # Task types
        r"from src\.core\.types\.task import": "from src.core.types.task import",
        r"from src\.types\.task import": "from src.core.types.task import",
        
        # Result types
        r"from src\.core\.types\.result import": "from src.core.types.result import",
        r"from src\.types\.result import": "from src.core.types.result import",
        
        # Context
        r"from src\.core\.types\.context import": "from src.core.types.context import",
        
        # Schemas
        r"from src\.schemas\.chat import": "from src.schemas.chat import",
        r"from src\.schemas\.run import": "from src.schemas.run import",
        r"from src\.schemas\.agent import": "from src.schemas.agent import",
        r"from src\.schemas\.task import": "from src.schemas.task import",
        
        # Agent imports
        r"from src\.agents\.evaluator\.agent import": "from src.agents.evaluator.agent import",
        r"from src\.agents\.writer\.agent import": "from src.agents.writer.agent import",
        r"from src\.agents\.guardrail\.agent import": "from src.agents.guardrail.agent import",
        r"from src\.agents\.rag\.agent import": "from src.agents.rag.agent import",
        r"from src\.agents\.research\.agent import": "from src.agents.research.agent import",
        r"from src\.agents\.editor\.agent import": "from src.agents.editor.agent import",
        r"from src\.agents\.critic\.agent import": "from src.agents.critic.agent import",
        r"from src\.agents\.ingest\.agent import": "from src.agents.ingest.agent import",
        r"from src\.agents\.data\.agent import": "from src.agents.data.agent import",
        
        # Service imports
        r"from src\.services\.chat_service import": "from src.services.chat_service import",
        r"from src\.services\.run_service import": "from src.services.run_service import",
        r"from src\.services\.memory_service import": "from src.services.memory_service import",
        r"from src\.services\.cost_service import": "from src.services.cost_service import",
        r"from src\.services\.intent_service import": "from src.services.intent_service import",
        r"from src\.services\.guardrail_service import": "from src.services.guardrail_service import",
        r"from src\.services\.human_loop_service import": "from src.services.human_loop_service import",
        r"from src\.services\.stream_service import": "from src.services.stream_service import",
        
        # Core imports
        r"from src\.core\.orchestrator import": "from src.core.orchestrator import",
        r"from src\.core\.planner import": "from src.core.planner import",
        r"from src\.core\.executor import": "from src.core.executor import",
        r"from src\.core\.dispatcher import": "from src.core.dispatcher import",
        r"from src\.core\.aggregator import": "from src.core.aggregator import",
        r"from src\.core\.presenter import": "from src.core.presenter import",
        
        # Infrastructure imports
        r"from src\.infrastructure\.repositories\.run_repo import": "from src.infrastructure.repositories.run_repo import",
        r"from src\.infrastructure\.database\.postgres import": "from src.infrastructure.database.postgres import",
        r"from src\.infrastructure\.cache\.redis_cache import": "from src.infrastructure.cache.redis_cache import",
        
        # Config imports
        r"from src\.config\.settings import": "from src.config.settings import",
        r"from src\.config\.gateway import": "from src.config.gateway import",
        r"from src\.config\.router import": "from src.config.router import",
        
        # External libs
        r"import backoff": "from src.shared.utils.retry import retry",
        r"from backoff import": "from src.shared.utils.retry import retry",
        r"import bcrypt": "import bcrypt",
        r"from bs4 import": "from bs4 import BeautifulSoup",
        r"import PyPDF2": "import PyPDF2",
        r"from PyPDF2 import": "import PyPDF2",
    }
    
    # Files to skip (auto-generated)
    SKIP_PATTERNS = [
        "__pycache__",
        ".venv",
        "venv",
        "site-packages",
        "migrations",
    ]
    
    def __init__(self, root_dir: str = "."):
        self.root = Path(root_dir).resolve()
        self.fixed_files: List[str] = []
        self.errors: List[str] = []
        self.total_fixes = 0
    
    def run(self) -> bool:
        """Chạy fix tất cả imports"""
        print("\n" + "="*70)
        print("🔧 FIXING ALL IMPORTS")
        print("="*70)
        
        src_path = self.root / "src"
        if not src_path.exists():
            print(f"❌ src/ not found at {src_path}")
            return False
        
        # Collect all Python files
        py_files = []
        for py_file in src_path.rglob("*.py"):
            should_skip = False
            for pattern in self.SKIP_PATTERNS:
                if pattern in str(py_file):
                    should_skip = True
                    break
            if not should_skip:
                py_files.append(py_file)
        
        print(f"\n📁 Found {len(py_files)} Python files")
        
        for py_file in py_files:
            self._fix_file(py_file)
        
        # Print summary
        print("\n" + "="*70)
        print("📊 SUMMARY")
        print("="*70)
        print(f"✅ Fixed: {len(self.fixed_files)} files")
        print(f"❌ Errors: {len(self.errors)}")
        print(f"📝 Total fixes: {self.total_fixes}")
        
        if self.fixed_files:
            print("\n📋 Fixed files:")
            for f in self.fixed_files[:20]:
                print(f"  ✅ {f}")
            if len(self.fixed_files) > 20:
                print(f"  ... and {len(self.fixed_files) - 20} more")
        
        if self.errors:
            print("\n❌ Errors:")
            for e in self.errors[:10]:
                print(f"  ❌ {e}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
        
        print("="*70)
        return True
    
    def _fix_file(self, file_path: Path):
        """Fix imports trong 1 file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original = content
            fixes_applied = 0
            
            for pattern, replacement in self.FIXES.items():
                if pattern in content:
                    content = content.replace(pattern, replacement)
                    fixes_applied += 1
            
            # Fix missing __future__ imports
            if "from __future__ import annotations" not in content and "from __future__" not in content:
                # Check if file uses type hints
                if ":" in content and "->" in content:
                    # Add __future__ import at top
                    lines = content.split("\n")
                    # Find first non-comment, non-empty line
                    insert_index = 0
                    for i, line in enumerate(lines):
                        if line.strip() and not line.strip().startswith("#"):
                            insert_index = i
                            break
                    lines.insert(insert_index, "from __future__ import annotations")
                    content = "\n".join(lines)
                    fixes_applied += 1
            
            if content != original:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.fixed_files.append(str(file_path.relative_to(self.root)))
                self.total_fixes += fixes_applied
                
        except Exception as e:
            self.errors.append(f"{file_path}: {e}")
    
    def create_missing_modules(self):
        """Tạo các module còn thiếu"""
        print("\n📄 Creating missing modules...")
        
        missing_paths = [
            ("src/shared/utils/rate_limiter.py", self._rate_limiter_content()),
            ("src/shared/utils/idempotency.py", self._idempotency_content()),
            ("src/shared/exceptions.py", self._exceptions_content()),
            ("src/shared/utils/retry.py", self._retry_content()),
            ("src/shared/utils/circuit_breaker.py", self._circuit_breaker_content()),
            ("src/observability/metrics.py", self._metrics_content()),
            ("src/observability/tracing.py", self._tracing_content()),
        ]
        
        for path, content in missing_paths:
            full_path = self.root / path
            if not full_path.exists():
                full_path.parent.mkdir(parents=True, exist_ok=True)
                with open(full_path, 'w') as f:
                    f.write(content)
                print(f"  ✅ Created: {path}")
            else:
                print(f"  ⏭️ Already exists: {path}")
    
    def _rate_limiter_content(self):
        return '''"""Rate Limiter"""
import time
from typing import Dict, Any

class RateLimiter:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self._limits = {}
    
    async def check(self, key: str, action: str, limit: int) -> bool:
        return True
'''
    
    def _idempotency_content(self):
        return '''"""Idempotency Manager"""
from typing import Dict, Any, Optional

class IdempotencyManager:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self._cache = {}
    
    async def get(self, key: str) -> Optional[Dict]:
        return self._cache.get(key)
    
    async def set(self, key: str, value: Dict, ttl: int = 3600) -> None:
        self._cache[key] = value
'''
    
    def _exceptions_content(self):
        return '''"""Shared exceptions"""

class ChatError(Exception):
    pass

class ValidationError(ChatError):
    pass

class RateLimitError(ChatError):
    pass

class IdempotencyError(ChatError):
    pass

class GuardrailError(ChatError):
    pass

class NotFoundError(ChatError):
    pass

class ConflictError(ChatError):
    pass
'''
    
    def _retry_content(self):
        return '''"""Retry decorator"""
import asyncio
from functools import wraps

def retry(max_attempts: int = 3, backoff: float = 1.0, exceptions: tuple = (Exception,)):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_error = e
                    await asyncio.sleep(backoff ** attempt)
            raise last_error
        return wrapper
    return decorator
'''
    
    def _circuit_breaker_content(self):
        return '''"""Circuit Breaker"""
import time

class CircuitBreaker:
    def __init__(self, name: str, failure_threshold: int = 5, timeout: int = 60):
        self.name = name
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.is_open = False
        self.last_failure_time = 0
    
    async def call(self, func, *args, **kwargs):
        if self.is_open:
            if time.time() - self.last_failure_time > self.timeout:
                self.is_open = False
                self.failures = 0
            else:
                raise Exception(f"Circuit breaker '{self.name}' is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self.failures = 0
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure_time = time.time()
            if self.failures >= self.failure_threshold:
                self.is_open = True
            raise e
'''
    
    def _metrics_content(self):
        return '''"""Metrics collector"""
class MetricsCollector:
    def __init__(self, name: str = "app"):
        self.name = name
        self._metrics = {}
    
    def record(self, key: str, value: float, tags: dict = None):
        self._metrics[key] = value
    
    def get_metrics(self):
        return self._metrics
'''
    
    def _tracing_content(self):
        return '''"""Tracing utilities"""
import uuid
from contextvars import ContextVar

trace_id_var: ContextVar[str] = ContextVar('trace_id', default='unknown')

def generate_trace_id() -> str:
    return str(uuid.uuid4())

def get_trace_headers() -> dict:
    return {"X-Trace-Id": trace_id_var.get()}

def start_span(name: str, trace_id: str = None):
    return {"name": name, "trace_id": trace_id or generate_trace_id()}

def end_span(span):
    pass
'''


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Fix all imports")
    parser.add_argument("--root", default=".", help="Root directory")
    parser.add_argument("--create", action="store_true", help="Create missing modules")
    args = parser.parse_args()
    
    fixer = ImportFixer(args.root)
    fixer.run()
    
    if args.create:
        fixer.create_missing_modules()
    
    print("\n💡 Next steps:")
    print("  1. Run: python scripts/check_all_imports.py")
    print("  2. Check if any imports still fail")
    print("  3. Fix remaining issues manually if needed")


if __name__ == "__main__":
    main()