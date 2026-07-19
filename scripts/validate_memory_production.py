#!/usr/bin/env python3
"""
Validate Memory Layer - Chuẩn Production
Kiểm tra toàn bộ memory: backends, consolidation, knowledge, long_term, short_term
Chạy: python scripts/validate_memory_production.py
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


class MemoryValidator:
    """Validate Memory Layer chuẩn production"""
    
    # Cấu trúc bắt buộc
    REQUIRED_STRUCTURE = {
        "backends": {
            "files": ["__init__.py", "mongodb_backend.py"],
            "optional": ["redis_backend.py", "qdrant_backend.py"],
        },
        "short_term": {
            "files": ["__init__.py", "redis_memory.py", "summarizer.py"],
            "optional": ["session_cache.py"],
        },
        "long_term": {
            "files": ["__init__.py", "episodic_store.py", "memory_extractor.py"],
            "optional": ["semantic_store.py"],
        },
        "knowledge": {
            "files": ["__init__.py", "namespace_manager.py", "qdrant_store.py"],
            "optional": ["graph_store.py"],
        },
        "consolidation": {
            "files": ["memory_clusterer.py", "nightly_job.py", "pruner.py"],
            "optional": ["compactor.py"],
        },
    }
    
    # Class bắt buộc trong từng file
    REQUIRED_CLASSES = {
        "short_term/redis_memory.py": ["RedisMemory", "ShortTermMemory"],
        "short_term/summarizer.py": ["Summarizer"],
        "long_term/episodic_store.py": ["EpisodicStore"],
        "long_term/memory_extractor.py": ["MemoryExtractor"],
        "knowledge/namespace_manager.py": ["NamespaceManager"],
        "knowledge/qdrant_store.py": ["QdrantStore"],
        "consolidation/memory_clusterer.py": ["MemoryClusterer"],
        "consolidation/nightly_job.py": ["NightlyJob"],
        "consolidation/pruner.py": ["Pruner"],
        "backends/mongodb_backend.py": ["MongoDBBackend"],
    }
    
    # Methods bắt buộc
    REQUIRED_METHODS = {
        "short_term/redis_memory.py": ["get", "set", "delete", "exists", "clear"],
        "long_term/episodic_store.py": ["save", "get", "search", "delete"],
        "long_term/memory_extractor.py": ["extract", "summarize"],
        "knowledge/qdrant_store.py": ["search", "insert", "delete", "update"],
        "consolidation/memory_clusterer.py": ["cluster", "merge"],
        "consolidation/nightly_job.py": ["run", "schedule"],
        "consolidation/pruner.py": ["prune", "should_prune"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.memory_path = self.root / "src" / "memory"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🧠 VALIDATING MEMORY LAYER - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Memory path: {self.memory_path}\n")
        
        if not self.memory_path.exists():
            self.result.errors.append("Memory directory not found")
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
        
        # 3. Specific checks
        self._check_backends()
        self._check_short_term()
        self._check_long_term()
        self._check_consolidation()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục"""
        print("📁 Checking directory structure...")
        
        for folder, config in self.REQUIRED_STRUCTURE.items():
            folder_path = self.memory_path / folder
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
                    self.result.errors.append(f"Missing file: {folder}/{file_name}")
                    print(f"    ❌ {file_name} (MISSING)")
            
            for file_name in config.get("optional", []):
                file_path = folder_path / file_name
                if file_path.exists():
                    print(f"    ✅ {file_name} (optional)")
                else:
                    self.result.info.append(f"Optional: {folder}/{file_name}")
                    print(f"    ℹ️ {file_name} (optional)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong memory"""
        self.all_py_files = list(self.memory_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in memory")
    
    # ============ CONTENT CHECKS ============
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        # Check memory không import từ infrastructure
        forbidden_imports = [
            "src.infrastructure",
            "src.services",
            "src.gateway",
        ]
        
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            for forbidden in forbidden_imports:
                if f"from {forbidden}" in content or f"import {forbidden}" in content:
                    rel_path = str(py_file.relative_to(self.memory_path))
                    self.result.errors.append(f"Memory imports {forbidden} in {rel_path}")
                    print(f"  ❌ {rel_path}: imports {forbidden}")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.memory_path / file_path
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
            full_path = self.memory_path / file_path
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
            "short_term/redis_memory.py",
            "long_term/episodic_store.py",
            "knowledge/qdrant_store.py",
            "consolidation/nightly_job.py",
            "backends/mongodb_backend.py",
        ]
        
        for file_path in important_files:
            full_path = self.memory_path / file_path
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
    
    # ============ SPECIFIC CHECKS ============
    
    def _check_backends(self):
        """Kiểm tra backends"""
        print("\n🗄️ Checking backends...")
        
        backends_path = self.memory_path / "backends"
        if not backends_path.exists():
            return
        
        # Check MongoDB backend
        mongo_file = backends_path / "mongodb_backend.py"
        if mongo_file.exists():
            with open(mongo_file) as f:
                content = f.read()
            if "MongoDB" in content or "mongodb" in content.lower():
                print("  ✅ mongodb_backend.py: MongoDB integration")
            else:
                self.result.warnings.append("mongodb_backend.py missing MongoDB implementation")
                print("  ⚠️ mongodb_backend.py: no MongoDB implementation")
    
    def _check_short_term(self):
        """Kiểm tra short-term memory"""
        print("\n⚡ Checking short-term memory...")
        
        short_term_path = self.memory_path / "short_term"
        if not short_term_path.exists():
            return
        
        redis_file = short_term_path / "redis_memory.py"
        if redis_file.exists():
            with open(redis_file) as f:
                content = f.read()
            if "Redis" in content or "redis" in content.lower():
                print("  ✅ redis_memory.py: Redis integration")
            else:
                self.result.warnings.append("redis_memory.py missing Redis implementation")
                print("  ⚠️ redis_memory.py: no Redis implementation")
        
        summarizer_file = short_term_path / "summarizer.py"
        if summarizer_file.exists():
            print("  ✅ summarizer.py: exists")
        else:
            self.result.warnings.append("summarizer.py missing")
            print("  ⚠️ summarizer.py: MISSING")
    
    def _check_long_term(self):
        """Kiểm tra long-term memory"""
        print("\n🧠 Checking long-term memory...")
        
        long_term_path = self.memory_path / "long_term"
        if not long_term_path.exists():
            return
        
        episodic_file = long_term_path / "episodic_store.py"
        if episodic_file.exists():
            print("  ✅ episodic_store.py: exists")
        else:
            self.result.warnings.append("episodic_store.py missing")
            print("  ⚠️ episodic_store.py: MISSING")
    
    def _check_consolidation(self):
        """Kiểm tra consolidation"""
        print("\n🔄 Checking consolidation...")
        
        consolidation_path = self.memory_path / "consolidation"
        if not consolidation_path.exists():
            return
        
        clusterer_file = consolidation_path / "memory_clusterer.py"
        if clusterer_file.exists():
            print("  ✅ memory_clusterer.py: exists")
        else:
            self.result.warnings.append("memory_clusterer.py missing")
            print("  ⚠️ memory_clusterer.py: MISSING")
        
        nightly_file = consolidation_path / "nightly_job.py"
        if nightly_file.exists():
            print("  ✅ nightly_job.py: exists")
        else:
            self.result.warnings.append("nightly_job.py missing")
            print("  ⚠️ nightly_job.py: MISSING")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 MEMORY LAYER VALIDATION REPORT")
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
        print(f"📊 MEMORY LAYER SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Memory Layer is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Memory Layer needs some improvements")
        else:
            print("❌ Memory Layer needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "MEMORY_VALIDATION_REPORT.json"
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
        
        # Bonus cho các module đã có
        if (self.memory_path / "short_term" / "redis_memory.py").exists():
            score += 0.3
        if (self.memory_path / "long_term" / "episodic_store.py").exists():
            score += 0.3
        if (self.memory_path / "knowledge" / "qdrant_store.py").exists():
            score += 0.3
        if (self.memory_path / "consolidation" / "nightly_job.py").exists():
            score += 0.3
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Memory Layer")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = MemoryValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()