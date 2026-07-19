#!/usr/bin/env python3
"""
Validate Cost Guard - Chuẩn Production
Kiểm tra toàn bộ cost guard: budget, token counting, cost calculation
Chạy: python scripts/validate_cost_guard_production.py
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


class CostGuardValidator:
    """Validate Cost Guard Layer chuẩn production"""
    
    # Cấu trúc bắt buộc
    REQUIRED_FILES = [
        "__init__.py",
        "budget_manager.py",
        "token_counter.py",
        "token_estimator.py",
        "cost_calculator.py",
        "budget_checker.py",
        "alert_manager.py",
        "models.py",
        "exceptions.py",
    ]
    
    # Class bắt buộc trong từng file
    REQUIRED_CLASSES = {
        "budget_manager.py": ["BudgetManager"],
        "token_counter.py": ["TokenCounter"],
        "token_estimator.py": ["TokenEstimator"],
        "cost_calculator.py": ["CostCalculator"],
        "budget_checker.py": ["BudgetChecker"],
        "alert_manager.py": ["AlertManager"],
        "models.py": ["Budget", "BudgetUsage", "CostEstimate"],
        "exceptions.py": ["CostGuardError", "InsufficientBudgetError", "TokenLimitError"],
    }
    
    # Methods bắt buộc
    REQUIRED_METHODS = {
        "budget_manager.py": ["get_budget", "create_budget", "deduct", "has_budget", "get_usage"],
        "token_counter.py": ["count_tokens", "count_messages", "estimate_cost"],
        "token_estimator.py": ["estimate", "estimate_cost"],
        "cost_calculator.py": ["calculate", "get_pricing"],
        "budget_checker.py": ["check", "get_remaining"],
        "alert_manager.py": ["check_alerts", "send_alert"],
    }
    
    # Pricing models required
    REQUIRED_PRICING = [
        "gpt-4",
        "gpt-4-turbo",
        "gpt-3.5-turbo",
        "claude-3-opus",
        "claude-3-sonnet",
    ]
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.cost_guard_path = self.root / "src" / "cost_guard"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("💰 VALIDATING COST GUARD - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Cost Guard path: {self.cost_guard_path}\n")
        
        if not self.cost_guard_path.exists():
            self.result.errors.append("Cost Guard directory not found")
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
        self._check_pricing()
        self._check_budget_logic()
        self._check_token_counting()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục"""
        print("📁 Checking required files...")
        
        for file_name in self.REQUIRED_FILES:
            file_path = self.cost_guard_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing file: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong cost_guard"""
        self.all_py_files = list(self.cost_guard_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in cost_guard")
    
    # ============ CONTENT CHECKS ============
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            # Check tiktoken import for token counting
            if "tiktoken" in content:
                print(f"  ✅ {py_file.name}: tiktoken imported")
            elif py_file.name == "token_counter.py":
                self.result.warnings.append("token_counter.py missing tiktoken import")
                print(f"  ⚠️ {py_file.name}: missing tiktoken import")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.cost_guard_path / file_path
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
            full_path = self.cost_guard_path / file_path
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
            "budget_manager.py",
            "token_counter.py",
            "cost_calculator.py",
            "budget_checker.py",
            "models.py",
        ]
        
        for file_path in important_files:
            full_path = self.cost_guard_path / file_path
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
    
    def _check_pricing(self):
        """Kiểm tra pricing models"""
        print("\n💲 Checking pricing models...")
        
        token_counter_path = self.cost_guard_path / "token_counter.py"
        if not token_counter_path.exists():
            return
        
        with open(token_counter_path) as f:
            content = f.read()
        
        found = []
        for model in self.REQUIRED_PRICING:
            if model in content:
                found.append(model)
                print(f"  ✅ {model}")
            else:
                self.result.warnings.append(f"Missing pricing for {model}")
                print(f"  ⚠️ {model} (MISSING)")
        
        if len(found) >= 3:
            print(f"  ✅ Found {len(found)} pricing models")
        else:
            self.result.warnings.append(f"Only {len(found)} pricing models found, expected at least 3")
    
    def _check_budget_logic(self):
        """Kiểm tra logic budget"""
        print("\n📊 Checking budget logic...")
        
        budget_manager_path = self.cost_guard_path / "budget_manager.py"
        if not budget_manager_path.exists():
            return
        
        with open(budget_manager_path) as f:
            content = f.read()
        
        # Check key operations
        operations = ["deduct", "has_budget", "get_budget", "create_budget"]
        for op in operations:
            if op in content:
                print(f"  ✅ {op}()")
            else:
                self.result.warnings.append(f"Missing {op} in budget_manager")
                print(f"  ⚠️ {op}() (MISSING)")
    
    def _check_token_counting(self):
        """Kiểm tra token counting"""
        print("\n🔢 Checking token counting...")
        
        token_counter_path = self.cost_guard_path / "token_counter.py"
        if not token_counter_path.exists():
            return
        
        with open(token_counter_path) as f:
            content = f.read()
        
        # Check count methods
        methods = ["count_tokens", "count_messages", "estimate_cost"]
        for method in methods:
            if method in content:
                print(f"  ✅ {method}()")
            else:
                self.result.warnings.append(f"Missing {method} in token_counter")
                print(f"  ⚠️ {method}() (MISSING)")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 COST GUARD VALIDATION REPORT")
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
        print(f"📊 COST GUARD SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Cost Guard is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Cost Guard needs some improvements")
        else:
            print("❌ Cost Guard needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "COST_GUARD_VALIDATION_REPORT.json"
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
        
        # Bonus cho các tính năng đã có
        if (self.cost_guard_path / "alert_manager.py").exists():
            score += 0.3
        if (self.cost_guard_path / "token_estimator.py").exists():
            score += 0.3
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Cost Guard")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = CostGuardValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()