#!/usr/bin/env python3
# scripts/validate_core.py
"""
Validate Core Module Structure - Kiểm tra core đã chuẩn production chưa
Chạy: python scripts/validate_core.py
"""

import os
import re
import ast
import sys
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


class CoreValidator:
    """Validate Core Module chuẩn production"""
    
    # Các file bắt buộc phải có trong core/
    REQUIRED_FILES = [
        "__init__.py",
        "orchestrator.py",
        "planner.py",
        "executor.py",
        "dispatcher.py",
        "aggregator.py",
        "presenter.py",
    ]
    
    # Các thư mục bắt buộc trong core/
    REQUIRED_DIRS = [
        "interfaces",
        "types",
        "exceptions",
        "engine",
        "resilience",
        "idempotency",
        "event",
        "state",
    ]
    
    # Các file bắt buộc trong từng thư mục con
    SUB_FILES = {
        "interfaces": ["agent.py", "memory.py"],
        "types": ["task.py", "result.py"],
        "exceptions": ["base.py"],
        "engine": ["worker_pool.py", "task_queue.py"],
        "resilience": ["retry.py", "circuit_breaker.py"],
        "idempotency": ["key_generator.py"],
        "event": ["event_bus.py", "handlers.py"],
        "state": ["run_state.py", "task_state.py"],
    }
    
    # Các class/function bắt buộc trong từng file
    REQUIRED_SYMBOLS = {
        "orchestrator.py": ["Orchestrator", "run", "register_agent"],
        "planner.py": ["Planner", "build_plan"],
        "executor.py": ["Executor", "execute_plan"],
        "dispatcher.py": ["Dispatcher", "dispatch"],
        "aggregator.py": ["Aggregator", "aggregate"],
        "presenter.py": ["Presenter", "format"],
        "engine/worker_pool.py": ["WorkerPool", "submit", "map"],
        "resilience/retry.py": ["retry"],
        "resilience/circuit_breaker.py": ["CircuitBreaker", "call"],
        "idempotency/key_generator.py": ["IdempotencyKey", "generate"],
        "event/event_bus.py": ["EventBus", "publish", "subscribe"],
        "state/run_state.py": ["RunState", "RunStatus"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.core_path = self.root / "src" / "core"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING CORE MODULE")
        print("="*70)
        print(f"📂 Core path: {self.core_path}\n")
        
        if not self.core_path.exists():
            self.result.errors.append(f"Core directory not found: {self.core_path}")
            self._print_report()
            return False
        
        # 1. Basic structure
        self._check_required_files()
        self._check_required_dirs()
        self._check_sub_files()
        
        # 2. Quality checks
        self._collect_py_files()
        self._check_init_files()
        self._check_imports()
        self._check_required_symbols()
        
        # 3. Architecture checks
        self._check_circular_imports()
        self._check_docstrings()
        self._check_empty_files()
        
        # 4. Interface checks
        self._check_interfaces()
        
        # 5. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ BASIC CHECKS ============
    
    def _check_required_files(self):
        """Kiểm tra file bắt buộc"""
        print("📄 Checking required files...")
        for file_name in self.REQUIRED_FILES:
            file_path = self.core_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing required file: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
    
    def _check_required_dirs(self):
        """Kiểm tra thư mục bắt buộc"""
        print("\n📁 Checking required directories...")
        for dir_name in self.REQUIRED_DIRS:
            dir_path = self.core_path / dir_name
            if dir_path.exists() and dir_path.is_dir():
                print(f"  ✅ {dir_name}/")
            else:
                self.result.errors.append(f"Missing required directory: {dir_name}")
                print(f"  ❌ {dir_name}/ (MISSING)")
    
    def _check_sub_files(self):
        """Kiểm tra file trong từng thư mục con"""
        print("\n📄 Checking sub-directory files...")
        for sub_dir, files in self.SUB_FILES.items():
            dir_path = self.core_path / sub_dir
            if not dir_path.exists():
                continue
            for file_name in files:
                file_path = dir_path / file_name
                if file_path.exists():
                    print(f"  ✅ {sub_dir}/{file_name}")
                else:
                    self.result.warnings.append(f"Missing file: {sub_dir}/{file_name}")
                    print(f"  ⚠️ {sub_dir}/{file_name} (MISSING - recommended)")
    
    # ============ QUALITY CHECKS ============
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong core"""
        self.all_py_files = list(self.core_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in core")
    
    def _check_init_files(self):
        """Kiểm tra __init__.py trong tất cả thư mục"""
        print("\n📦 Checking __init__.py files...")
        
        init_dirs = []
        for item in self.core_path.rglob("*"):
            if item.is_dir() and "__pycache__" not in str(item):
                init_file = item / "__init__.py"
                if not init_file.exists():
                    init_dirs.append(str(item.relative_to(self.core_path)))
        
        if init_dirs:
            for d in init_dirs[:5]:
                self.result.warnings.append(f"Missing __init__.py: {d}")
                print(f"  ⚠️ {d}/ (no __init__.py)")
            if len(init_dirs) > 5:
                print(f"  ... and {len(init_dirs) - 5} more")
        else:
            print("  ✅ All directories have __init__.py")
    
    def _check_imports(self):
        """Kiểm tra import trong core"""
        print("\n🔍 Checking imports...")
        
        # Các import KHÔNG được phép trong core (core không được import từ bên ngoài)
        FORBIDDEN_IMPORTS = [
            "src.agents",
            "src.services",
            "src.gateway",
            "src.memory",
            "src.planning",
            "src.workers",
            "src.streaming",
        ]
        
        violations = []
        for file in self.all_py_files:
            try:
                with open(file) as f:
                    content = f.read()
                for forbidden in FORBIDDEN_IMPORTS:
                    if f"from {forbidden}" in content or f"import {forbidden}" in content:
                        violations.append((str(file.relative_to(self.core_path)), forbidden))
            except Exception:
                pass
        
        if violations:
            for file, imp in violations[:5]:
                self.result.errors.append(f"Core imports external module: {file} -> {imp}")
                print(f"  ❌ {file}: imports {imp} (violates core isolation)")
        else:
            print("  ✅ No forbidden imports found")
    
    def _check_required_symbols(self):
        """Kiểm tra các class/function bắt buộc"""
        print("\n🔍 Checking required symbols...")
        
        for file_pattern, symbols in self.REQUIRED_SYMBOLS.items():
            # Tìm file trong core
            file_path = self.core_path / file_pattern
            if not file_path.exists():
                self.result.warnings.append(f"File not found for symbol check: {file_pattern}")
                print(f"  ⚠️ {file_pattern} (not found)")
                continue
            
            try:
                with open(file_path) as f:
                    content = f.read()
                tree = ast.parse(content)
                
                # Lấy tất cả class và function
                defined_symbols = set()
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        defined_symbols.add(node.name)
                    elif isinstance(node, ast.FunctionDef):
                        defined_symbols.add(node.name)
                    elif isinstance(node, ast.AsyncFunctionDef):
                        defined_symbols.add(node.name)
                
                # Kiểm tra từng symbol bắt buộc
                missing = []
                for symbol in symbols:
                    if symbol not in defined_symbols:
                        missing.append(symbol)
                
                if missing:
                    self.result.errors.append(f"Missing symbols in {file_pattern}: {missing}")
                    print(f"  ❌ {file_pattern}: missing {missing}")
                else:
                    print(f"  ✅ {file_pattern}: all symbols found")
                    
            except Exception as e:
                self.result.warnings.append(f"Cannot parse {file_pattern}: {e}")
                print(f"  ⚠️ {file_pattern}: cannot parse")
    
    def _check_circular_imports(self):
        """Kiểm tra circular imports trong core"""
        print("\n🔄 Checking circular imports...")
        
        # Build import graph
        import_graph = {}
        for file in self.all_py_files:
            try:
                with open(file) as f:
                    content = f.read()
                
                imports = re.findall(r'from src\.core\.([\w.]+) import', content)
                imports += re.findall(r'import src\.core\.([\w.]+)', content)
                
                file_key = str(file.relative_to(self.core_path))
                import_graph[file_key] = list(set(imports))
            except Exception:
                pass
        
        # Simple cycle detection
        cycles = []
        for file, imports in import_graph.items():
            for imp in imports:
                if imp in file or imp + ".py" in file:
                    cycles.append((file, imp))
        
        if cycles:
            for file, imp in cycles[:5]:
                self.result.warnings.append(f"Potential circular import: {file} ↔ {imp}")
                print(f"  ⚠️ {file} ↔ {imp}")
        else:
            print("  ✅ No obvious circular imports")
    
    def _check_docstrings(self):
        """Kiểm tra docstring cho các file quan trọng"""
        print("\n📝 Checking docstrings...")
        
        important_files = [
            "orchestrator.py",
            "planner.py",
            "executor.py",
            "interfaces/agent.py",
            "engine/worker_pool.py",
        ]
        
        for file_name in important_files:
            file_path = self.core_path / file_name
            if not file_path.exists():
                continue
            
            try:
                with open(file_path) as f:
                    content = f.read()
                tree = ast.parse(content)
                docstring = ast.get_docstring(tree)
                
                if docstring:
                    print(f"  ✅ {file_name}: has docstring")
                else:
                    self.result.warnings.append(f"Missing docstring: {file_name}")
                    print(f"  ⚠️ {file_name}: no docstring")
            except Exception:
                pass
    
    def _check_empty_files(self):
        """Kiểm tra file rỗng"""
        print("\n📄 Checking empty files...")
        
        empty_files = []
        for file in self.all_py_files:
            if file.stat().st_size < 20:  # < 20 bytes
                empty_files.append(str(file.relative_to(self.core_path)))
        
        if empty_files:
            for f in empty_files[:5]:
                self.result.warnings.append(f"Empty file: {f}")
                print(f"  ⚠️ {f} (empty or too small)")
            if len(empty_files) > 5:
                print(f"  ... and {len(empty_files) - 5} more")
        else:
            print("  ✅ No empty files")
    
    def _check_interfaces(self):
        """Kiểm tra interface định nghĩa đúng"""
        print("\n🔌 Checking interfaces...")
        
        interface_file = self.core_path / "interfaces" / "agent.py"
        if not interface_file.exists():
            self.result.warnings.append("interfaces/agent.py not found")
            return
        
        try:
            with open(interface_file) as f:
                content = f.read()
            tree = ast.parse(content)
            
            # Tìm class IAgent
            has_interface = False
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name == "IAgent":
                    has_interface = True
                    # Kiểm tra abstract methods
                    abstract_methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            # Check if it's abstract (has @abstractmethod)
                            is_abstract = False
                            for decorator in item.decorator_list:
                                if isinstance(decorator, ast.Name) and decorator.id == "abstractmethod":
                                    is_abstract = True
                                    break
                            if is_abstract:
                                abstract_methods.append(item.name)
                    
                    required_methods = ["execute", "get_name"]
                    missing = [m for m in required_methods if m not in abstract_methods]
                    
                    if missing:
                        self.result.errors.append(f"IAgent missing abstract methods: {missing}")
                        print(f"  ❌ IAgent missing: {missing}")
                    else:
                        print("  ✅ IAgent interface is valid")
                    break
            
            if not has_interface:
                self.result.errors.append("IAgent interface not found")
                print("  ❌ IAgent not found")
                
        except Exception as e:
            self.result.warnings.append(f"Cannot parse interface: {e}")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 CORE VALIDATION REPORT")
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
        
        # Scoring
        print("\n" + "-"*70)
        score = self._calculate_score()
        print(f"📊 CORE SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Core is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Core needs some improvements")
        else:
            print("❌ Core needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "CORE_VALIDATION_REPORT.json"
        with open(report_path, 'w') as f:
            import json
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "score": score,
                "passed": not self.result.errors,
                "errors": self.result.errors,
                "warnings": self.result.warnings,
                "files_scanned": len(self.all_py_files)
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")
    
    def _calculate_score(self) -> float:
        """Tính điểm core"""
        score = 10.0
        
        # Trừ điểm cho mỗi error
        score -= len(self.result.errors) * 0.5
        
        # Trừ điểm cho mỗi warning
        score -= len(self.result.warnings) * 0.1
        
        # Bonus cho các module đã có
        if (self.core_path / "engine/worker_pool.py").exists():
            score += 0.5
        if (self.core_path / "resilience/retry.py").exists():
            score += 0.5
        if (self.core_path / "resilience/circuit_breaker.py").exists():
            score += 0.5
        if (self.core_path / "idempotency/key_generator.py").exists():
            score += 0.5
        if (self.core_path / "event/event_bus.py").exists():
            score += 0.5
        if (self.core_path / "state/run_state.py").exists():
            score += 0.5
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate Core module")
    parser.add_argument("--root", default=".", help="Root directory of project")
    args = parser.parse_args()
    
    validator = CoreValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()