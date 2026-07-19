#!/usr/bin/env python3
"""
Validate Schemas - Chuẩn Production
Kiểm tra toàn bộ schemas: cấu trúc, fields, validation, Pydantic models
Chạy: python scripts/validate_schemas_production.py
"""

import os
import sys
import ast
import json
import importlib
from pathlib import Path
from typing import Dict, List, Set, Optional, Any, get_type_hints
from dataclasses import dataclass, field
from datetime import datetime
import pydantic


@dataclass
class ValidationResult:
    passed: bool = True
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    info: List[str] = field(default_factory=list)


class SchemasValidator:
    """Validate Schemas Layer chuẩn production"""
    
    # Danh sách schema files cần có
    REQUIRED_SCHEMAS = {
        "base.py": ["BaseSchema"],
        "chat.py": ["ChatRequest", "ChatResponse", "ChatStatus"],
        "run.py": ["RunCreate", "RunUpdate", "RunResponse", "RunStatus", "RunPriority"],
        "agent.py": ["AgentDTO", "AgentResult", "AgentStatus"],
        "task.py": ["Task", "TaskResult", "TaskStatus"],
        "result.py": ["Result", "ResultStatus"],
        "user.py": ["User", "UserCreate", "UserUpdate"],
        "session.py": ["Session", "SessionCreate"],
        "memory.py": ["MemoryEntry", "MemorySearchResult"],
        "cost.py": ["CostEntry", "CostSummary"],
        "event.py": ["Event", "EventType"],
    }
    
    # Field validation rules
    FIELD_RULES = {
        "ChatRequest": {
            "message": {"type": "str", "min_length": 1, "max_length": 10000},
            "user_id": {"type": "str", "min_length": 1},
        },
        "RunCreate": {
            "user_id": {"type": "str", "min_length": 1},
            "intent": {"type": "str", "min_length": 1},
            "input_message": {"type": "str", "min_length": 1},
        },
        "RunResponse": {
            "run_id": {"type": "str", "min_length": 1},
            "user_id": {"type": "str", "min_length": 1},
            "status": {"type": "enum"},
        },
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.schemas_path = self.root / "src" / "schemas"
        self.result = ValidationResult()
        self.all_py_files = []
        self.loaded_modules = {}
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING SCHEMAS - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Schemas path: {self.schemas_path}\n")
        
        if not self.schemas_path.exists():
            self.result.errors.append("Schemas directory not found")
            self._print_report()
            return False
        
        # 1. Structure checks
        self._check_structure()
        
        # 2. File content checks
        self._collect_py_files()
        self._check_imports()
        self._check_classes()
        self._check_fields()
        self._check_enums()
        self._check_docstrings()
        self._check_pydantic_models()
        
        # 3. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục schemas"""
        print("📁 Checking schemas structure...")
        
        for file_name, classes in self.REQUIRED_SCHEMAS.items():
            file_path = self.schemas_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing schema file: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong schemas"""
        self.all_py_files = list(self.schemas_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in schemas")
    
    # ============ CONTENT CHECKS ============
    
    def _check_imports(self):
        """Kiểm tra imports trong schemas"""
        print("\n🔍 Checking imports...")
        
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            # Check Pydantic import
            if "BaseModel" not in content and "pydantic" not in content:
                rel_path = str(py_file.relative_to(self.schemas_path))
                if rel_path != "__init__.py":
                    self.result.warnings.append(f"{rel_path}: missing Pydantic import")
                    print(f"  ⚠️ {rel_path}: no Pydantic import")
            else:
                rel_path = str(py_file.relative_to(self.schemas_path))
                print(f"  ✅ {rel_path}: Pydantic imported")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking schema classes...")
        
        for file_name, classes in self.REQUIRED_SCHEMAS.items():
            file_path = self.schemas_path / file_name
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                content = f.read()
            
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_name}: {cls}")
                else:
                    self.result.warnings.append(f"Missing class {cls} in {file_name}")
                    print(f"  ⚠️ {file_name}: {cls} (MISSING)")
    
    def _check_fields(self):
        """Kiểm tra field validation"""
        print("\n📐 Checking field validation...")
        
        for model_name, rules in self.FIELD_RULES.items():
            # Tìm file chứa model này
            found = False
            for py_file in self.all_py_files:
                with open(py_file) as f:
                    content = f.read()
                    if f"class {model_name}" in content:
                        found = True
                        file_name = py_file.name
                        
                        # Check if fields have validation
                        for field, rule in rules.items():
                            if f"{field}:" in content or f"{field} =" in content:
                                # Check for Field() with validation
                                if "Field(" in content and rule.get("min_length"):
                                    if f"min_length={rule['min_length']}" in content:
                                        print(f"  ✅ {file_name}: {model_name}.{field} validated")
                                    else:
                                        self.result.warnings.append(f"{model_name}.{field} missing min_length")
                                        print(f"  ⚠️ {file_name}: {model_name}.{field} no min_length")
                            else:
                                self.result.warnings.append(f"{model_name}.{field} not found")
                                print(f"  ⚠️ {file_name}: {model_name}.{field} NOT FOUND")
                        break
            
            if not found:
                self.result.warnings.append(f"Model {model_name} not found in any file")
                print(f"  ⚠️ {model_name}: NOT FOUND")
    
    def _check_enums(self):
        """Kiểm tra Enum definitions"""
        print("\n🔢 Checking enums...")
        
        enum_files = ["chat.py", "run.py", "task.py", "result.py", "event.py"]
        enum_patterns = [
            "class ChatStatus",
            "class RunStatus",
            "class RunPriority",
            "class TaskStatus",
            "class ResultStatus",
            "class EventType",
        ]
        
        for pattern in enum_patterns:
            found = False
            for py_file in self.all_py_files:
                with open(py_file) as f:
                    content = f.read()
                    if pattern in content:
                        found = True
                        print(f"  ✅ {py_file.name}: {pattern}")
                        break
            if not found:
                self.result.warnings.append(f"Enum {pattern} not found")
                print(f"  ⚠️ {pattern}: NOT FOUND")
    
    def _check_docstrings(self):
        """Kiểm tra docstring"""
        print("\n📝 Checking docstrings...")
        
        important_files = ["base.py", "chat.py", "run.py", "agent.py", "task.py"]
        
        for file_name in important_files:
            file_path = self.schemas_path / file_name
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                content = f.read()
            
            try:
                tree = ast.parse(content)
                docstring = ast.get_docstring(tree)
                if docstring:
                    print(f"  ✅ {file_name}: has docstring")
                else:
                    self.result.warnings.append(f"Missing docstring: {file_name}")
                    print(f"  ⚠️ {file_name}: no docstring")
            except Exception:
                pass
    
    def _check_pydantic_models(self):
        """Kiểm tra Pydantic models"""
        print("\n📦 Checking Pydantic models...")
        
        model_count = 0
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            # Count BaseModel classes
            lines = content.split("\n")
            for line in lines:
                if "class" in line and "BaseModel" in line:
                    model_count += 1
                    print(f"  ✅ {py_file.name}: {line.strip()}")
        
        if model_count == 0:
            self.result.warnings.append("No Pydantic models found")
            print("  ⚠️ No models found")
        else:
            print(f"\n  📊 Total models: {model_count}")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 SCHEMAS VALIDATION REPORT")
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
        print(f"📊 SCHEMAS SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Schemas are PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Schemas need some improvements")
        else:
            print("❌ Schemas need significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "SCHEMAS_VALIDATION_REPORT.json"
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
        
        # Bonus for having more models
        for file_name in self.REQUIRED_SCHEMAS:
            if (self.schemas_path / file_name).exists():
                score += 0.1
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Schemas")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = SchemasValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()