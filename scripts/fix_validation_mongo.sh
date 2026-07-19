#!/bin/bash
# scripts/fix_validation_mongo.sh

echo "================================================================"
echo "🔧 FIXING VALIDATION - MONGODB"
echo "================================================================"

# 1. Sửa file validate_infrastructure_production.py
cat > scripts/validate_infrastructure_production.py << 'EOF'
#!/usr/bin/env python3
"""
Validate Infrastructure - Chuẩn Production (MongoDB)
"""

import os
import sys
import ast
import json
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


class InfrastructureValidator:
    """Validate Infrastructure Layer với MongoDB"""
    
    REQUIRED_STRUCTURE = {
        "clients": {
            "files": ["__init__.py", "llm_client.py"],
            "optional": ["embedding_client.py", "vector_client.py"],
        },
        "repositories": {
            "files": ["__init__.py", "base.py", "run_repo.py"],
            "optional": ["agent_repo.py", "task_repo.py", "memory_repo.py"],
        },
        "storage": {
            "files": ["__init__.py"],
            "optional": ["qdrant_backend.py", "redis_backend.py", "minio_backend.py"],
        },
        "database": {
            "files": ["__init__.py", "mongodb.py"],
            "optional": [],
        },
        "cache": {
            "files": ["__init__.py", "redis_cache.py"],
            "optional": [],
        },
    }
    
    REQUIRED_CLASSES = {
        "clients/llm_client.py": ["LLMClient"],
        "repositories/base.py": ["BaseRepository"],
        "repositories/run_repo.py": ["RunRepository"],
        "storage/qdrant_backend.py": ["QdrantBackend"],
        "storage/redis_backend.py": ["RedisBackend"],
        "storage/minio_backend.py": ["MinIOBackend"],
        "database/mongodb.py": ["MongoDBDatabase"],
        "cache/redis_cache.py": ["RedisCache"],
    }
    
    REQUIRED_METHODS = {
        "repositories/base.py": ["create", "get", "update", "delete", "list"],
        "repositories/run_repo.py": ["create", "get", "update", "delete", "soft_delete", "list"],
        "clients/llm_client.py": ["chat", "chat_with_tools"],
        "storage/qdrant_backend.py": ["search", "insert", "delete"],
        "storage/redis_backend.py": ["get", "set", "delete", "exists"],
        "storage/minio_backend.py": ["upload", "download", "delete", "list"],
        "database/mongodb.py": ["connect", "disconnect", "insert_one", "find_one", "find_many", "update_one", "delete_one"],
        "cache/redis_cache.py": ["get", "set", "delete", "exists"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.infrastructure_path = self.root / "src" / "infrastructure"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        print("\n" + "="*70)
        print("🔍 VALIDATING INFRASTRUCTURE - PRODUCTION STANDARD (MongoDB)")
        print("="*70)
        print(f"📂 Infrastructure path: {self.infrastructure_path}\n")
        
        if not self.infrastructure_path.exists():
            self.result.errors.append("Infrastructure directory not found")
            self._print_report()
            return False
        
        self._check_structure()
        self._collect_py_files()
        self._check_classes()
        self._check_methods()
        self._check_imports()
        self._check_docstrings()
        self._check_database()
        self._check_storage()
        self._print_report()
        
        return self.result.passed
    
    def _check_structure(self):
        print("📁 Checking directory structure...")
        for folder, config in self.REQUIRED_STRUCTURE.items():
            folder_path = self.infrastructure_path / folder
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
        self.all_py_files = list(self.infrastructure_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in infrastructure")
    
    def _check_classes(self):
        print("\n🏗️ Checking classes...")
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.infrastructure_path / file_path
            if not full_path.exists():
                continue
            with open(full_path) as f:
                content = f.read()
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_path}: {cls}")
                else:
                    self.result.errors.append(f"Missing class {cls} in {file_path}")
                    print(f"  ❌ {file_path}: {cls} (MISSING)")
    
    def _check_methods(self):
        print("\n🔧 Checking methods...")
        for file_path, methods in self.REQUIRED_METHODS.items():
            full_path = self.infrastructure_path / file_path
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
    
    def _check_imports(self):
        print("\n🔍 Checking imports...")
        forbidden = ["src.services", "src.agents", "src.gateway"]
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            for fb in forbidden:
                if f"from {fb}" in content or f"import {fb}" in content:
                    rel = str(py_file.relative_to(self.infrastructure_path))
                    self.result.errors.append(f"Infrastructure imports {fb} in {rel}")
                    print(f"  ❌ {rel}: imports {fb}")
    
    def _check_docstrings(self):
        print("\n📝 Checking docstrings...")
        important = [
            "clients/llm_client.py",
            "repositories/base.py",
            "repositories/run_repo.py",
            "database/mongodb.py",
            "cache/redis_cache.py",
            "storage/minio_backend.py",
        ]
        for file_path in important:
            full_path = self.infrastructure_path / file_path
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
    
    def _check_database(self):
        print("\n🗄️ Checking database...")
        db_path = self.infrastructure_path / "database" / "mongodb.py"
        if db_path.exists():
            print("  ✅ mongodb.py: MongoDB integration")
            with open(db_path) as f:
                content = f.read()
            required = ["connect", "disconnect", "insert_one", "find_one", "find_many"]
            for method in required:
                if f"def {method}" in content or f"async def {method}" in content:
                    print(f"    ✅ {method}()")
                else:
                    self.result.warnings.append(f"Missing {method} in mongodb.py")
                    print(f"    ⚠️ {method}() (MISSING)")
        else:
            self.result.errors.append("mongodb.py not found")
            print("  ❌ mongodb.py (MISSING)")
    
    def _check_storage(self):
        print("\n💾 Checking storage...")
        storage_path = self.infrastructure_path / "storage"
        if not storage_path.exists():
            return
        
        for backend in ["minio_backend.py", "qdrant_backend.py", "redis_backend.py"]:
            path = storage_path / backend
            if path.exists():
                name = backend.replace("_backend.py", "").upper()
                print(f"  ✅ {backend}: {name} integration")
            else:
                self.result.info.append(f"Optional: {backend}")
                print(f"  ℹ️ {backend} (optional)")
    
    def _print_report(self):
        print("\n" + "="*70)
        print("📊 INFRASTRUCTURE VALIDATION REPORT (MongoDB)")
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
        
        score = 10.0
        score -= len(self.result.errors) * 0.5
        score -= len(self.result.warnings) * 0.1
        score = round(max(0, min(10, score)), 1)
        
        print("\n" + "-"*70)
        print(f"📊 INFRASTRUCTURE SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Infrastructure is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Infrastructure needs some improvements")
        else:
            print("❌ Infrastructure needs significant work")
        print("="*70)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    validator = InfrastructureValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()
EOF

echo "✅ Validation script updated for MongoDB!"
echo "📋 Run: python scripts/validate_infrastructure_production.py"