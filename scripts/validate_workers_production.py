#!/usr/bin/env python3
"""
Validate Workers - Chuẩn Production with RabbitMQ
Kiểm tra toàn bộ workers: structure, RabbitMQ, executors, tasks
Chạy: python scripts/validate_workers_production.py
"""

import os
import sys
import json
import ast
from pathlib import Path
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ValidationResult:
    passed: bool = True
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    info: List[str] = field(default_factory=list)


class WorkersValidator:
    """Validate Workers Layer chuẩn production với RabbitMQ"""
    
    # Cấu trúc bắt buộc
    REQUIRED_STRUCTURE = {
        "clients": {
            "files": ["__init__.py"],
            "optional": ["rabbitmq_client.py", "redis_client.py"],
        },
        "common": {
            "files": ["__init__.py", "base_worker.py"],
            "optional": ["logger.py", "metrics.py"],
        },
        "executors": {
            "files": ["__init__.py", "agent_executor.py", "task_executor.py"],
            "optional": ["batch_executor.py", "parallel_executor.py"],
        },
        "resolver": {
            "files": ["__init__.py", "task_resolver.py"],
            "optional": ["dependency_resolver.py"],
        },
        "retry": {
            "files": ["__init__.py", "retry_handler.py", "backoff.py"],
            "optional": ["dead_letter.py"],
        },
        "scheduler": {
            "files": ["__init__.py", "task_scheduler.py"],
            "optional": ["cron_scheduler.py", "periodic_scheduler.py"],
        },
        "tasks": {
            "files": ["__init__.py"],
            "optional": ["agent_tasks.py", "memory_tasks.py", "ingest_tasks.py"],
        },
    }
    
    # Required files (chính)
    REQUIRED_FILES = [
        "__init__.py",
        "worker.py",  # Main worker entry
        "rabbitmq_worker.py",  # RabbitMQ worker
        "health_api.py",
    ]
    
    # Required classes in files
    REQUIRED_CLASSES = {
        "rabbitmq_worker.py": ["RabbitMQWorker", "WorkerPool"],
        "worker.py": ["BaseWorker", "WorkerManager"],
        "health_api.py": ["HealthAPI", "WorkerHealth"],
        "common/base_worker.py": ["BaseWorker"],
        "executors/agent_executor.py": ["AgentExecutor"],
        "executors/task_executor.py": ["TaskExecutor"],
        "resolver/task_resolver.py": ["TaskResolver"],
        "retry/retry_handler.py": ["RetryHandler"],
        "retry/backoff.py": ["BackoffStrategy"],
        "scheduler/task_scheduler.py": ["TaskScheduler"],
    }
    
    # Required methods
    REQUIRED_METHODS = {
        "rabbitmq_worker.py": ["start", "stop", "process_message", "acknowledge", "reject"],
        "worker.py": ["start", "stop", "submit_task", "get_status"],
        "executors/agent_executor.py": ["execute", "cancel", "get_status"],
        "executors/task_executor.py": ["execute_task", "handle_failure"],
        "retry/retry_handler.py": ["handle_retry", "should_retry"],
        "scheduler/task_scheduler.py": ["schedule", "cancel", "list_scheduled"],
    }
    
    # RabbitMQ required
    RABBITMQ_REQUIRED = [
        "connection",
        "channel",
        "queue_declare",
        "basic_consume",
        "basic_publish",
        "basic_ack",
        "basic_nack",
    ]
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.workers_path = self.root / "src" / "workers"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("👷 VALIDATING WORKERS - PRODUCTION STANDARD (RabbitMQ)")
        print("="*70)
        print(f"📂 Workers path: {self.workers_path}\n")
        
        if not self.workers_path.exists():
            self.result.errors.append("Workers directory not found")
            self._print_report()
            return False
        
        # 1. Structure checks
        self._check_structure()
        
        # 2. File content checks
        self._collect_py_files()
        self._check_imports()
        self._check_classes()
        self._check_methods()
        self._check_docstrings()
        
        # 3. RabbitMQ checks
        self._check_rabbitmq()
        
        # 4. Worker health checks
        self._check_health_api()
        
        # 5. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục"""
        print("📁 Checking directory structure...")
        
        for folder, config in self.REQUIRED_STRUCTURE.items():
            folder_path = self.workers_path / folder
            if not folder_path.exists():
                self.result.errors.append(f"Missing folder: {folder}")
                print(f"  ❌ {folder}/ (MISSING)")
                continue
            
            print(f"  ✅ {folder}/")
            
            for file_name in config.get("files", []):
                file_path = folder_path / file_name
                if file_path.exists():
                    print(f"    ✅ {file_name}")
                else:
                    self.result.warnings.append(f"Missing: {folder}/{file_name}")
                    print(f"    ⚠️ {file_name} (MISSING)")
            
            for file_name in config.get("optional", []):
                file_path = folder_path / file_name
                if file_path.exists():
                    print(f"    ✅ {file_name} (optional)")
                else:
                    self.result.info.append(f"Optional: {folder}/{file_name}")
                    print(f"    ℹ️ {file_name} (optional)")
        
        # Check required root files
        print("\n📄 Checking root files...")
        for file_name in self.REQUIRED_FILES:
            file_path = self.workers_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.warnings.append(f"Missing: {file_name}")
                print(f"  ⚠️ {file_name} (MISSING)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong workers"""
        self.all_py_files = list(self.workers_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in workers")
    
    # ============ CONTENT CHECKS ============
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        # Check workers không import từ agents (direct) hoặc gateway
        forbidden_imports = [
            "src.agents",
            "src.gateway",
        ]
        
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            for forbidden in forbidden_imports:
                if f"from {forbidden}" in content or f"import {forbidden}" in content:
                    rel_path = str(py_file.relative_to(self.workers_path))
                    self.result.warnings.append(f"Worker imports {forbidden} in {rel_path}")
                    print(f"  ⚠️ {rel_path}: imports {forbidden}")
        
        # Check RabbitMQ import
        rabbitmq_files = list(self.workers_path.rglob("*rabbitmq*.py"))
        for py_file in rabbitmq_files:
            with open(py_file) as f:
                content = f.read()
            if "aio_pika" in content or "pika" in content:
                print(f"  ✅ {py_file.name}: RabbitMQ imported")
            else:
                self.result.warnings.append(f"{py_file.name}: missing RabbitMQ import")
                print(f"  ⚠️ {py_file.name}: no RabbitMQ import")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.workers_path / file_path
            if not full_path.exists():
                continue
            
            with open(full_path) as f:
                content = f.read()
            
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_path}: {cls}")
                else:
                    self.result.warnings.append(f"Missing class {cls} in {file_path}")
                    print(f"  ⚠️ {file_path}: {cls} (MISSING)")
    
    def _check_methods(self):
        """Kiểm tra methods"""
        print("\n🔧 Checking methods...")
        
        for file_path, methods in self.REQUIRED_METHODS.items():
            full_path = self.workers_path / file_path
            if not full_path.exists():
                continue
            
            with open(full_path) as f:
                content = f.read()
            
            for method in methods:
                if f"def {method}" in content or f"async def {method}" in content:
                    print(f"  ✅ {file_path}: {method}()")
                else:
                    self.result.warnings.append(f"Missing {method} in {file_path}")
                    print(f"  ⚠️ {file_path}: {method}() (MISSING)")
    
    def _check_docstrings(self):
        """Kiểm tra docstring"""
        print("\n📝 Checking docstrings...")
        
        important_files = [
            "rabbitmq_worker.py",
            "worker.py",
            "health_api.py",
            "common/base_worker.py",
            "executors/agent_executor.py",
        ]
        
        for file_path in important_files:
            full_path = self.workers_path / file_path
            if not full_path.exists():
                continue
            
            with open(full_path) as f:
                content = f.read()
            
            try:
                tree = ast.parse(content)
                docstring = ast.get_docstring(tree)
                if docstring:
                    print(f"  ✅ {file_path}: has docstring")
                else:
                    self.result.warnings.append(f"Missing docstring: {file_path}")
                    print(f"  ⚠️ {file_path}: no docstring")
            except Exception:
                pass
    
    # ============ RABBITMQ CHECKS ============
    
    def _check_rabbitmq(self):
        """Kiểm tra RabbitMQ integration"""
        print("\n🐇 Checking RabbitMQ integration...")
        
        # Find RabbitMQ files
        rabbitmq_files = list(self.workers_path.rglob("*rabbitmq*.py"))
        if not rabbitmq_files:
            self.result.warnings.append("No RabbitMQ files found")
            print("  ⚠️ No RabbitMQ files found")
            return
        
        for py_file in rabbitmq_files:
            with open(py_file) as f:
                content = f.read()
            
            found = []
            for item in self.RABBITMQ_REQUIRED:
                if item in content:
                    found.append(item)
            
            if len(found) >= 5:
                print(f"  ✅ {py_file.name}: RabbitMQ integration")
                for item in found:
                    print(f"    ✅ {item}")
            else:
                self.result.warnings.append(f"{py_file.name}: incomplete RabbitMQ integration")
                print(f"  ⚠️ {py_file.name}: incomplete RabbitMQ integration")
                missing = [item for item in self.RABBITMQ_REQUIRED if item not in found]
                print(f"    Missing: {missing}")
    
    def _check_health_api(self):
        """Kiểm tra health API"""
        print("\n🏥 Checking health API...")
        
        health_file = self.workers_path / "health_api.py"
        if not health_file.exists():
            self.result.warnings.append("health_api.py missing")
            print("  ⚠️ health_api.py missing")
            return
        
        with open(health_file) as f:
            content = f.read()
        
        # Check health endpoints
        endpoints = ["/health", "/ready", "/live"]
        found = []
        for endpoint in endpoints:
            if endpoint in content:
                found.append(endpoint)
                print(f"  ✅ {endpoint}")
            else:
                print(f"  ⚠️ {endpoint} (MISSING)")
        
        if len(found) < 2:
            self.result.warnings.append("health_api.py missing endpoints")
            print("  ⚠️ health_api.py missing required endpoints")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 WORKERS VALIDATION REPORT (RabbitMQ)")
        print("="*70)
        
        print(f"\n📁 Files scanned: {len(self.all_py_files)}")
        
        if self.result.errors:
            print(f"\n❌ ERRORS: {len(self.result.errors)}")
            for e in self.result.errors[:10]:
                print(f"  ❌ {e}")
        else:
            print("\n✅ No errors found")
        
        if self.result.warnings:
            print(f"\n⚠️ WARNINGS: {len(self.result.warnings)}")
            for w in self.result.warnings[:10]:
                print(f"  ⚠️ {w}")
        else:
            print("\n✅ No warnings found")
        
        if self.result.info:
            print(f"\nℹ️ INFO: {len(self.result.info)}")
            for i in self.result.info[:5]:
                print(f"  ℹ️ {i}")
        
        # Scoring
        print("\n" + "-"*70)
        score = self._calculate_score()
        print(f"📊 WORKERS SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Workers are PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Workers need some improvements")
        else:
            print("❌ Workers need significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "WORKERS_VALIDATION_REPORT.json"
        with open(report_path, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "score": score,
                "passed": not self.result.errors,
                "errors": self.result.errors,
                "warnings": self.result.warnings,
                "info": self.result.info,
                "files_scanned": len(self.all_py_files)
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")
    
    def _calculate_score(self) -> float:
        """Tính điểm"""
        score = 10.0
        score -= len(self.result.errors) * 0.5
        score -= len(self.result.warnings) * 0.1
        
        # Bonus cho RabbitMQ
        rabbitmq_files = list(self.workers_path.rglob("*rabbitmq*.py"))
        if rabbitmq_files:
            score += 0.5
        
        # Bonus cho health API
        if (self.workers_path / "health_api.py").exists():
            score += 0.5
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Workers")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = WorkersValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()