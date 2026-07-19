# scripts/validate_production.py
#!/usr/bin/env python3
"""
Validate cấu trúc production - Kiểm tra toàn diện dự án
Chạy: python scripts/validate_production.py
"""

import os
import re
import sys
import ast
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ValidationResult:
    """Kết quả validation"""
    passed: bool = True
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    info: List[str] = field(default_factory=list)


class ProductionValidator:
    """Validate cấu trúc production chuẩn"""
    
    # Cấu trúc thư mục bắt buộc
    REQUIRED_DIRS = [
        "src/gateway",
        "src/gateway/routes",
        "src/gateway/routes/v1",
        "src/gateway/middleware",
        "src/gateway/environments",
        "src/services",
        "src/core",
        "src/core/interfaces",
        "src/core/types",
        "src/core/exceptions",
        "src/agents",
        "src/infrastructure",
        "src/infrastructure/clients",
        "src/infrastructure/repositories",
        "src/infrastructure/storage",
        "src/memory",
        "src/memory/backends",
        # "src/planning",  # Moved to core/
        "src/workers",
        "src/prompts",
        "src/prompts/templates",
        "src/observability",
        "src/schemas",
        "src/config",
        "src/utils",
        "src/adapters",
        "tests/unit",
        "tests/integration",
        "tests/e2e",
        "scripts",
    ]
    
    # File bắt buộc
    REQUIRED_FILES = [
        "src/main.py",
        "src/gateway/app.py",
        "src/gateway/routes/v1/chat.py",
        "src/gateway/routes/v1/stream.py",
        "src/gateway/routes/v1/health.py",
        "src/gateway/routes/v1/metrics.py",
        "src/gateway/middleware/auth.py",
        "src/gateway/middleware/rate_limit.py",
        "src/gateway/middleware/logging.py",
        "src/gateway/environments/base.py",
        "src/gateway/environments/development.py",
        "src/gateway/environments/staging.py",
        "src/gateway/environments/production.py",
        "src/core/orchestrator.py",
        "src/core/planner.py",
        "src/core/executor.py",
        "src/core/dispatcher.py",
        "src/core/aggregator.py",
        "src/core/presenter.py",
        "src/core/interfaces/agent.py",
        "src/core/interfaces/memory.py",
        "src/core/types/task.py",
        "src/core/types/result.py",
        "src/core/exceptions/base.py",
        "src/services/chat_service.py",
        "src/services/stream_service.py",
        "src/services/cost_service.py",
        "src/services/guardrail_service.py",
        "src/services/human_loop_service.py",
        "src/agents/base.py",
        "src/agents/registry.py",
        "src/infrastructure/clients/llm_client.py",
        "src/infrastructure/repositories/base.py",
        "src/infrastructure/storage/redis_backend.py",
        "src/infrastructure/storage/qdrant_backend.py",
        "src/memory/manager.py",
        "src/observability/logger.py",
        "src/observability/tracer.py",
        "src/observability/metrics.py",
        "src/prompts/router.py",
        "src/config/settings.py",
        "src/config/gateway.py",
        "src/utils/retry.py",
        "src/utils/circuit_breaker.py",
        "src/utils/logger.py",
        "src/adapters/__init__.py",
        "requirements.txt",
        "Dockerfile",
        "docker-compose.yml",
        "pyproject.toml",
        ".env.example",
        "README.md",
    ]
    
    # File KHÔNG được phép tồn tại (legacy)
    FORBIDDEN_PATHS = [
        "src/orchestrator",
        # "src/planning",  # Moved to core/
        "src/parallel",
        "src/message_bus",
        "src/clients",
        "src/human_loop",
        "src/streaming",
        "src/gateway/main.py",
        "src/gateway/proxy",
        "src/gateway/websocket",
        "src/gateway/services",
        "src/agent_service",
        "src/file_service",
        "src/ui",
    ]
    
    # Import patterns KHÔNG được phép
    FORBIDDEN_IMPORTS = [
        r"from src\.orchestrator\.",
        r"import src\.orchestrator\.",
        r"from src\.planning\.",
        r"import src\.planning\.",
        r"from src\.parallel\.",
        r"import src\.parallel\.",
        r"from src\.message_bus\.",
        r"import src\.message_bus\.",
        r"from src\.clients\.",
        r"import src\.clients\.",
        r"from src\.human_loop\.",
        r"import src\.human_loop\.",
        r"from src\.streaming\.",
        r"import src\.streaming\.",
        r"from src\.agent_service\.",
        r"import src\.agent_service\.",
        r"from src\.file_service\.",
        r"import src\.file_service\.",
        r"from src\.ui\.",
        r"import src\.ui\.",
        r"from src\.gateway\.main",
        r"import src\.gateway\.main",
        r"from src\.gateway\.proxy",
        r"import src\.gateway\.proxy",
        r"from src\.gateway\.websocket",
        r"import src\.gateway\.websocket",
    ]
    
    # File phải có docstring
    REQUIRED_DOCSTRINGS = [
        "src/main.py",
        "src/gateway/app.py",
        "src/core/orchestrator.py",
        "src/services/chat_service.py",
        "src/agents/base.py",
    ]
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING PRODUCTION STRUCTURE")
        print("="*70)
        print(f"📂 Root: {self.root}\n")
        
        # 1. Basic structure
        self._check_directories()
        self._check_files()
        self._check_forbidden_paths()
        
        # 2. Import validation
        self._collect_py_files()
        self._check_imports()
        self._check_circular_imports()
        
        # 3. Quality checks
        self._check_docstrings()
        self._check_init_files()
        self._check_empty_files()
        
        # 4. Architecture checks
        self._check_agent_structure()
        self._check_core_structure()
        self._check_service_structure()
        
        # 5. Configuration checks
        self._check_config_files()
        self._check_env_file()
        
        # Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ BASIC CHECKS ============
    
    def _check_directories(self):
        """Kiểm tra thư mục bắt buộc"""
        print("📁 Checking required directories...")
        for dir_path in self.REQUIRED_DIRS:
            target = self.root / dir_path
            if target.exists() and target.is_dir():
                print(f"  ✅ {dir_path}")
            else:
                self.result.errors.append(f"Missing directory: {dir_path}")
                print(f"  ❌ {dir_path} (MISSING)")
    
    def _check_files(self):
        """Kiểm tra file bắt buộc"""
        print("\n📄 Checking required files...")
        for file_path in self.REQUIRED_FILES:
            target = self.root / file_path
            if target.exists() and target.is_file():
                print(f"  ✅ {file_path}")
            else:
                self.result.errors.append(f"Missing file: {file_path}")
                print(f"  ❌ {file_path} (MISSING)")
    
    def _check_forbidden_paths(self):
        """Kiểm tra file/folder KHÔNG được phép tồn tại"""
        print("\n🚫 Checking forbidden paths...")
        for path in self.FORBIDDEN_PATHS:
            target = self.root / path
            if target.exists():
                self.result.warnings.append(f"Forbidden path exists: {path}")
                print(f"  ⚠️ {path} (SHOULD BE REMOVED)")
            else:
                print(f"  ✅ {path}")
    
    # ============ IMPORT CHECKS ============
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py"""
        self.all_py_files = list(self.root.rglob("src/**/*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files")
    
    def _check_imports(self):
        """Kiểm tra import KHÔNG được phép"""
        print("\n🔍 Checking imports...")
        violations = []
        
        for file in self.all_py_files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                for pattern in self.FORBIDDEN_IMPORTS:
                    if re.search(pattern, content):
                        violations.append((str(file.relative_to(self.root)), pattern))
            
            except Exception as e:
                self.result.warnings.append(f"Cannot read {file}: {e}")
        
        if violations:
            for file, pattern in violations[:5]:
                self.result.errors.append(f"Forbidden import in {file}: {pattern}")
                print(f"  ❌ {file}: {pattern}")
            if len(violations) > 5:
                print(f"  ... and {len(violations) - 5} more")
        else:
            print("  ✅ No forbidden imports found")
    
    def _check_circular_imports(self):
        """Kiểm tra circular imports (đơn giản)"""
        print("\n🔄 Checking for potential circular imports...")
        
        import_graph = {}
        for file in self.all_py_files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                imports = re.findall(r'from src\.([\w.]+) import', content)
                imports += re.findall(r'import src\.([\w.]+)', content)
                
                file_key = str(file.relative_to(self.root))
                import_graph[file_key] = list(set(imports))
            
            except Exception:
                pass
        
        # Simple cycle detection (limited)
        for file, imports in list(import_graph.items())[:20]:
            for imp in imports:
                if imp in file:
                    self.result.warnings.append(f"Potential circular import: {file} ↔ {imp}")
                    print(f"  ⚠️ {file} ↔ {imp}")
        
        if not self.result.errors:
            print("  ✅ No obvious circular imports")
    
    # ============ QUALITY CHECKS ============
    
    def _check_docstrings(self):
        """Kiểm tra docstring"""
        print("\n📝 Checking docstrings...")
        
        for file_path in self.REQUIRED_DOCSTRINGS:
            target = self.root / file_path
            if not target.exists():
                continue
            
            try:
                with open(target, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                has_docstring = ast.get_docstring(tree) is not None
                
                if has_docstring:
                    print(f"  ✅ {file_path}")
                else:
                    self.result.warnings.append(f"Missing docstring: {file_path}")
                    print(f"  ⚠️ {file_path} (no docstring)")
            
            except Exception as e:
                self.result.warnings.append(f"Cannot parse {file_path}: {e}")
    
    def _check_init_files(self):
        """Kiểm tra __init__.py files"""
        print("\n📦 Checking __init__.py files...")
        
        init_files = list(self.root.rglob("src/**/__init__.py"))
        init_count = len(init_files)
        
        # Check if each directory has __init__.py
        dirs = [d for d in self.root.rglob("src/*") if d.is_dir()]
        missing_init = []
        
        for d in dirs:
            if not (d / "__init__.py").exists():
                missing_init.append(str(d.relative_to(self.root)))
        
        if missing_init:
            for d in missing_init[:5]:
                self.result.warnings.append(f"Missing __init__.py: {d}")
                print(f"  ⚠️ {d} (no __init__.py)")
            if len(missing_init) > 5:
                print(f"  ... and {len(missing_init) - 5} more")
        else:
            print(f"  ✅ All {init_count} directories have __init__.py")
    
    def _check_empty_files(self):
        """Kiểm tra file rỗng"""
        print("\n📄 Checking empty files...")
        
        empty_files = []
        for file in self.all_py_files:
            if file.stat().st_size < 10:  # < 10 bytes
                empty_files.append(str(file.relative_to(self.root)))
        
        if empty_files:
            for f in empty_files[:5]:
                self.result.warnings.append(f"Empty file: {f}")
                print(f"  ⚠️ {f} (empty)")
            if len(empty_files) > 5:
                print(f"  ... and {len(empty_files) - 5} more")
        else:
            print("  ✅ No empty files")
    
    # ============ ARCHITECTURE CHECKS ============
    
    def _check_agent_structure(self):
        """Kiểm tra cấu trúc agent"""
        print("\n🤖 Checking agent structure...")
        
        agent_dir = self.root / "src/agents"
        if not agent_dir.exists():
            return
        
        for agent in agent_dir.iterdir():
            if agent.is_dir() and not agent.name.startswith("__"):
                required = [
                    agent / "__init__.py",
                    agent / "agent.py",
                    agent / "config.py",
                ]
                
                optional = [
                    agent / "prompts.py",
                    agent / "schemas.py",
                    agent / "state.py",
                    agent / "exceptions.py",
                    agent / "tools",
                ]
                
                has_required = all(r.exists() for r in required)
                if has_required:
                    print(f"  ✅ {agent.name}/")
                else:
                    missing = [r.name for r in required if not r.exists()]
                    self.result.errors.append(f"Agent {agent.name} missing: {missing}")
                    print(f"  ❌ {agent.name}/ (missing: {missing})")
    
    def _check_core_structure(self):
        """Kiểm tra cấu trúc core"""
        print("\n⚙️ Checking core structure...")
        
        core_dir = self.root / "src/core"
        if not core_dir.exists():
            return
        
        required = [
            "orchestrator.py",
            "planner.py",
            "executor.py",
            "dispatcher.py",
            "aggregator.py",
            "presenter.py",
        ]
        
        for f in required:
            target = core_dir / f
            if target.exists():
                print(f"  ✅ {f}")
            else:
                self.result.errors.append(f"Missing core file: {f}")
                print(f"  ❌ {f} (MISSING)")
    
    def _check_service_structure(self):
        """Kiểm tra cấu trúc services"""
        print("\n📊 Checking services structure...")
        
        services_dir = self.root / "src/services"
        if not services_dir.exists():
            return
        
        required = [
            "chat_service.py",
            "stream_service.py",
            "cost_service.py",
            "guardrail_service.py",
            "human_loop_service.py",
        ]
        
        for f in required:
            target = services_dir / f
            if target.exists():
                print(f"  ✅ {f}")
            else:
                self.result.warnings.append(f"Missing service file: {f}")
                print(f"  ⚠️ {f} (MISSING - optional)")
    
    # ============ CONFIG CHECKS ============
    
    def _check_config_files(self):
        """Kiểm tra file config"""
        print("\n⚙️ Checking config files...")
        
        config_files = [
            "config/settings.py",
            "config/gateway.py",
            "config/router.py",
        ]
        
        for f in config_files:
            target = self.root / "src" / f
            if target.exists():
                print(f"  ✅ {f}")
            else:
                self.result.warnings.append(f"Missing config: {f}")
                print(f"  ⚠️ {f} (MISSING)")
    
    def _check_env_file(self):
        """Kiểm tra .env file"""
        print("\n🔐 Checking environment files...")
        
        env_example = self.root / ".env.example"
        if env_example.exists():
            print("  ✅ .env.example")
        else:
            self.result.warnings.append("Missing .env.example")
            print("  ⚠️ .env.example (MISSING)")
        
        env_file = self.root / ".env"
        if env_file.exists():
            print("  ✅ .env")
        else:
            self.result.info.append(".env not found (optional for local dev)")
            print("  ℹ️ .env (not found - optional)")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 VALIDATION REPORT")
        print("="*70)
        
        print(f"\n📁 Files scanned: {len(self.all_py_files)}")
        
        if self.result.errors:
            print(f"\n❌ ERRORS: {len(self.result.errors)}")
            for e in self.result.errors[:10]:
                print(f"  ❌ {e}")
            if len(self.result.errors) > 10:
                print(f"  ... and {len(self.result.errors) - 10} more")
        else:
            print("\n✅ No errors found")
        
        if self.result.warnings:
            print(f"\n⚠️ WARNINGS: {len(self.result.warnings)}")
            for w in self.result.warnings[:10]:
                print(f"  ⚠️ {w}")
            if len(self.result.warnings) > 10:
                print(f"  ... and {len(self.result.warnings) - 10} more")
        else:
            print("\n✅ No warnings found")
        
        print("\n" + "="*70)
        if self.result.errors:
            print("❌ VALIDATION FAILED - Please fix errors")
        else:
            print("✅ VALIDATION PASSED - Structure is production ready!")
        print("="*70)
        
        # Save report
        report_path = self.root / "VALIDATION_REPORT.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "passed": not self.result.errors,
                "errors": self.result.errors,
                "warnings": self.result.warnings,
                "info": self.result.info,
                "files_scanned": len(self.all_py_files)
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate production structure")
    parser.add_argument("--root", default=".", help="Root directory of project")
    args = parser.parse_args()
    
    validator = ProductionValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()