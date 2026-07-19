#!/usr/bin/env python3
"""
Validate Config - Chuẩn Production
Kiểm tra toàn bộ config: structure, environment variables, settings
Chạy: python scripts/validate_config_production.py
"""

import os
import sys
import json
import importlib.util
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


class ConfigValidator:
    """Validate Config Layer chuẩn production"""
    
    REQUIRED_FILES = [
        "__init__.py",
        "settings.py",
        "development.py",
        "staging.py",
        "production.py",
    ]
    
    REQUIRED_CATEGORIES = {
        "APP": ["APP_NAME", "APP_VERSION", "ENV", "DEBUG"],
        "API": ["API_HOST", "API_PORT", "API_PREFIX"],
        "SECURITY": ["SECRET_KEY"],
        "DATABASE": ["MONGODB_URL", "MONGODB_DB"],
        "REDIS": ["REDIS_URL"],
        "QDRANT": ["QDRANT_URL", "QDRANT_COLLECTION"],
        "MINIO": ["MINIO_ENDPOINT", "MINIO_ACCESS_KEY", "MINIO_SECRET_KEY", "MINIO_BUCKET"],
        "LLM": ["OPENAI_API_KEY", "LLM_PROVIDER", "LLM_MODEL"],
        "AGENT": ["AGENT_MAX_STEPS", "AGENT_TIMEOUT"],
    }
    
    ENV_FILES = [".env", ".env.example"]
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.config_path = self.root / "src" / "config"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        print("\n" + "="*70)
        print("🔍 VALIDATING CONFIG - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Config path: {self.config_path}\n")
        
        if not self.config_path.exists():
            self.result.errors.append("Config directory not found")
            self._print_report()
            return False
        
        self._check_structure()
        self._collect_py_files()
        self._check_imports()
        self._check_classes()
        self._check_settings_content()
        self._check_environment_files()
        self._check_validators()
        self._check_docstrings()
        
        self._print_report()
        return self.result.passed
    
    def _check_structure(self):
        print("📁 Checking config structure...")
        for file_name in self.REQUIRED_FILES:
            file_path = self.config_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
    
    def _collect_py_files(self):
        self.all_py_files = list(self.config_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in config")
    
    def _check_imports(self):
        print("\n🔍 Checking imports...")
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            if "pydantic_settings" in content or "BaseSettings" in content:
                print(f"  ✅ {py_file.name}: pydantic_settings")
            else:
                if py_file.name not in ["__init__.py"]:
                    print(f"  ⚠️ {py_file.name}: no pydantic_settings")
    
    def _check_classes(self):
        print("\n🏗️ Checking config classes...")
        class_checks = {
            "settings.py": ["Settings"],
            "development.py": ["DevelopmentSettings"],
            "staging.py": ["StagingSettings"],
            "production.py": ["ProductionSettings"],
        }
        for file_name, classes in class_checks.items():
            file_path = self.config_path / file_name
            if not file_path.exists():
                continue
            with open(file_path) as f:
                content = f.read()
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_name}: {cls}")
                else:
                    print(f"  ⚠️ {file_name}: {cls} (MISSING)")
    
    def _check_settings_content(self):
        print("\n⚙️ Checking settings content...")
        settings_file = self.config_path / "settings.py"
        if not settings_file.exists():
            return
        
        with open(settings_file) as f:
            content = f.read()
        
        for category, fields in self.REQUIRED_CATEGORIES.items():
            for field in fields:
                if field in content:
                    print(f"  ✅ {field}")
                else:
                    self.result.warnings.append(f"Missing field: {field}")
                    print(f"  ⚠️ {field} (MISSING)")
    
    def _check_environment_files(self):
        print("\n🔐 Checking environment files...")
        for env_file in self.ENV_FILES:
            file_path = self.root / env_file
            if file_path.exists():
                print(f"  ✅ {env_file}")
            else:
                if env_file == ".env.example":
                    self.result.warnings.append(f"Missing {env_file}")
                    print(f"  ⚠️ {env_file} (MISSING)")
                else:
                    print(f"  ℹ️ {env_file} (optional)")
    
    def _check_validators(self):
        print("\n✅ Checking validators...")
        settings_file = self.config_path / "settings.py"
        if not settings_file.exists():
            return
        with open(settings_file) as f:
            content = f.read()
        if "@validator" in content:
            print("  ✅ Has validators")
        else:
            print("  ⚠️ No validators found")
    
    def _check_docstrings(self):
        print("\n📝 Checking docstrings...")
        for file_name in ["settings.py", "development.py", "staging.py", "production.py"]:
            file_path = self.config_path / file_name
            if not file_path.exists():
                continue
            with open(file_path) as f:
                content = f.read()
            if '"""' in content or "'''" in content:
                print(f"  ✅ {file_name}: has docstring")
            else:
                print(f"  ⚠️ {file_name}: no docstring")
    
    def _print_report(self):
        print("\n" + "="*70)
        print("📊 CONFIG VALIDATION REPORT")
        print("="*70)
        print(f"\n📁 Files scanned: {len(self.all_py_files)}")
        
        if self.result.errors:
            print(f"\n❌ ERRORS: {len(self.result.errors)}")
            for e in self.result.errors:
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
            for i in self.result.info:
                print(f"  ℹ️ {i}")
        
        score = 10.0
        score -= len(self.result.errors) * 0.5
        score -= len(self.result.warnings) * 0.1
        score = round(max(0, min(10, score)), 1)
        
        print("\n" + "-"*70)
        print(f"📊 CONFIG SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Config is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Config needs some improvements")
        else:
            print("❌ Config needs significant work")
        print("="*70)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    validator = ConfigValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()
