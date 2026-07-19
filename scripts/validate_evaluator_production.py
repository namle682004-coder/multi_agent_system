#!/usr/bin/env python3
"""
Validate Evaluator Agent - Chuẩn Production
Kiểm tra toàn diện Evaluator Agent: cấu trúc, imports, class, methods, quality
Chạy: python scripts/validate_evaluator_production.py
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


class EvaluatorAgentValidator:
    """Validate Evaluator Agent chuẩn production"""
    
    # File bắt buộc (tối thiểu)
    REQUIRED_FILES = [
        "__init__.py",
        "agent.py",
        "config.py",
        "prompts.py",
        "schemas.py",
        "state.py",
        "exceptions.py",
    ]
    
    # File nên có (recommended)
    RECOMMENDED_FILES = [
        "tools/__init__.py",
        "tools/scorer.py",
        "tools/analyzer.py",
        "metrics/__init__.py",
        "metrics/ragas.py",
        "tests/__init__.py",
        "tests/test_agent.py",
    ]
    
    # File KHÔNG được phép có
    FORBIDDEN_FILES = [
        "api/",
        "client/",
        "core/",
        "services/",
        "storage/",
        "workers/",
        "Dockerfile",
        "factory.py",
        "main.py",
        "models.py",
        "config/",
        "prompts/",
        "repositories/",
        "monitoring/",
        "eval/",
    ]
    
    # Class bắt buộc trong từng file
    REQUIRED_CLASSES = {
        "agent.py": ["EvaluatorAgent"],
        "config.py": ["EvaluatorConfig"],
        "schemas.py": ["EvaluatorInput", "EvaluatorOutput"],
        "state.py": ["EvaluatorState"],
        "exceptions.py": ["EvaluatorError", "ScoreError", "AnalysisError"],
    }
    
    # Methods bắt buộc trong EvaluatorAgent
    REQUIRED_METHODS = [
        "__init__",
        "execute",
        "_evaluate_relevance",
        "_evaluate_coherence",
        "_evaluate_accuracy",
        "_calculate_overall_score",
    ]
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.evaluator_path = self.root / "src" / "agents" / "evaluator"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING EVALUATOR AGENT - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Evaluator path: {self.evaluator_path}\n")
        
        if not self.evaluator_path.exists():
            self.result.errors.append(f"Evaluator Agent directory not found: {self.evaluator_path}")
            self._print_report()
            return False
        
        # 1. Structure checks
        self._check_required_files()
        self._check_forbidden_files()
        self._check_recommended_files()
        
        # 2. File content checks
        self._collect_py_files()
        self._check_imports()
        self._check_classes()
        self._check_methods()
        self._check_docstrings()
        self._check_schemas()
        self._check_prompts()
        
        # 3. Quality checks
        self._check_empty_files()
        self._check_agent_extends_base()
        self._check_tools()
        self._check_metrics()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_required_files(self):
        """Kiểm tra file bắt buộc"""
        print("📄 Checking required files...")
        for file_name in self.REQUIRED_FILES:
            file_path = self.evaluator_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing required file: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
    
    def _check_forbidden_files(self):
        """Kiểm tra file KHÔNG được phép có"""
        print("\n🚫 Checking forbidden files...")
        for pattern in self.FORBIDDEN_FILES:
            path = self.evaluator_path / pattern
            if path.exists():
                self.result.warnings.append(f"Forbidden file/folder exists: {pattern}")
                print(f"  ⚠️ {pattern} (SHOULD BE REMOVED)")
            else:
                print(f"  ✅ {pattern}")
    
    def _check_recommended_files(self):
        """Kiểm tra file nên có"""
        print("\n📄 Checking recommended files...")
        for file_name in self.RECOMMENDED_FILES:
            file_path = self.evaluator_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.info.append(f"Recommended file missing: {file_name}")
                print(f"  ℹ️ {file_name} (RECOMMENDED)")
    
    # ============ CONTENT CHECKS ============
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong Evaluator"""
        self.all_py_files = list(self.evaluator_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in Evaluator Agent")
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        agent_file = self.evaluator_path / "agent.py"
        if not agent_file.exists():
            return
        
        with open(agent_file) as f:
            content = f.read()
        
        # Check imports from core
        required_imports = [
            "from src.agents.base import BaseAgent",
            "from src.core.types.task import Task, TaskResult",
        ]
        
        for imp in required_imports:
            if imp in content:
                print(f"  ✅ {imp}")
            else:
                self.result.warnings.append(f"Missing import: {imp}")
                print(f"  ⚠️ {imp} (MISSING - recommended)")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_name, classes in self.REQUIRED_CLASSES.items():
            file_path = self.evaluator_path / file_name
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                content = f.read()
            
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_name}: {cls}")
                else:
                    self.result.errors.append(f"Missing class {cls} in {file_name}")
                    print(f"  ❌ {file_name}: {cls} (MISSING)")
    
    def _check_methods(self):
        """Kiểm tra methods trong EvaluatorAgent"""
        print("\n🔧 Checking EvaluatorAgent methods...")
        
        agent_file = self.evaluator_path / "agent.py"
        if not agent_file.exists():
            return
        
        with open(agent_file) as f:
            content = f.read()
        
        for method in self.REQUIRED_METHODS:
            if f"def {method}" in content or f"async def {method}" in content:
                print(f"  ✅ {method}()")
            else:
                self.result.errors.append(f"Missing method: {method}()")
                print(f"  ❌ {method}() (MISSING)")
    
    def _check_docstrings(self):
        """Kiểm tra docstring"""
        print("\n📝 Checking docstrings...")
        
        important_files = ["agent.py", "config.py", "schemas.py", "state.py", "prompts.py"]
        
        for file_name in important_files:
            file_path = self.evaluator_path / file_name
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
                self.result.warnings.append(f"Cannot parse {file_name}")
    
    def _check_schemas(self):
        """Kiểm tra schemas có validation không"""
        print("\n📐 Checking schemas...")
        
        schemas_file = self.evaluator_path / "schemas.py"
        if not schemas_file.exists():
            return
        
        with open(schemas_file) as f:
            content = f.read()
        
        if "BaseModel" in content:
            print("  ✅ Uses Pydantic BaseModel")
        else:
            self.result.warnings.append("schemas.py does not use Pydantic BaseModel")
            print("  ⚠️ No BaseModel found")
        
        if "Field(" in content:
            print("  ✅ Uses Field validation")
        else:
            self.result.info.append("Consider adding Field validation")
            print("  ℹ️ No Field validation found")
    
    def _check_prompts(self):
        """Kiểm tra prompts có cấu trúc tốt"""
        print("\n📝 Checking prompts...")
        
        prompts_file = self.evaluator_path / "prompts.py"
        if not prompts_file.exists():
            return
        
        with open(prompts_file) as f:
            content = f.read()
        
        if "SYSTEM_PROMPT" in content:
            print("  ✅ Has SYSTEM_PROMPT")
        else:
            self.result.warnings.append("Missing SYSTEM_PROMPT")
            print("  ⚠️ No SYSTEM_PROMPT found")
    
    def _check_empty_files(self):
        """Kiểm tra file rỗng"""
        print("\n📄 Checking empty files...")
        
        empty_files = []
        for file in self.all_py_files:
            if file.stat().st_size < 50:
                empty_files.append(str(file.relative_to(self.evaluator_path)))
        
        if empty_files:
            for f in empty_files:
                self.result.warnings.append(f"Empty file: {f}")
                print(f"  ⚠️ {f} (empty or too small)")
        else:
            print("  ✅ No empty files")
    
    def _check_agent_extends_base(self):
        """Kiểm tra EvaluatorAgent extends BaseAgent"""
        print("\n🔌 Checking inheritance...")
        
        agent_file = self.evaluator_path / "agent.py"
        if not agent_file.exists():
            return
        
        with open(agent_file) as f:
            content = f.read()
        
        if "class EvaluatorAgent(BaseAgent)" in content:
            print("  ✅ EvaluatorAgent extends BaseAgent")
        elif "class EvaluatorAgent" in content:
            self.result.warnings.append("EvaluatorAgent does not extend BaseAgent")
            print("  ⚠️ EvaluatorAgent does not extend BaseAgent")
        else:
            self.result.errors.append("EvaluatorAgent class not found")
            print("  ❌ EvaluatorAgent class not found")
    
    def _check_tools(self):
        """Kiểm tra tools"""
        print("\n🛠️ Checking tools...")
        
        tools_dir = self.evaluator_path / "tools"
        if not tools_dir.exists():
            self.result.info.append("No tools directory (optional)")
            print("  ℹ️ No tools directory found")
            return
        
        tool_files = list(tools_dir.glob("*.py"))
        if tool_files:
            print(f"  ✅ Found {len(tool_files)} tool files")
            for f in tool_files:
                print(f"    - {f.name}")
        else:
            self.result.info.append("tools directory is empty")
            print("  ℹ️ tools directory is empty")
    
    def _check_metrics(self):
        """Kiểm tra metrics"""
        print("\n📊 Checking metrics...")
        
        metrics_dir = self.evaluator_path / "metrics"
        if not metrics_dir.exists():
            self.result.info.append("No metrics directory (optional)")
            print("  ℹ️ No metrics directory found")
            return
        
        metric_files = list(metrics_dir.glob("*.py"))
        if metric_files:
            print(f"  ✅ Found {len(metric_files)} metric files")
            for f in metric_files:
                print(f"    - {f.name}")
        else:
            self.result.info.append("metrics directory is empty")
            print("  ℹ️ metrics directory is empty")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 EVALUATOR AGENT VALIDATION REPORT")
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
        print(f"📊 EVALUATOR AGENT SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Evaluator Agent is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Evaluator Agent needs some improvements")
        elif score >= 5:
            print("❌ Evaluator Agent needs significant work")
        else:
            print("❌ Evaluator Agent is not production ready")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "EVALUATOR_VALIDATION_REPORT.json"
        import json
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
        
        for file_name in self.RECOMMENDED_FILES:
            if (self.evaluator_path / file_name).exists():
                score += 0.1
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Evaluator Agent")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = EvaluatorAgentValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()