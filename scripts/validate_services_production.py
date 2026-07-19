#!/usr/bin/env python3
"""
Validate Services - Chuẩn Production
Kiểm tra tái cấu trúc services: cost_guard → services/cost/
Chạy: python scripts/validate_services_production.py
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


class ServicesValidator:
    """Validate Services Layer chuẩn production"""
    
    # Service structure - MỖI SERVICE LÀ 1 FOLDER
    REQUIRED_SERVICE_FOLDERS = [
        "chat",
        "run",
        "cost",
        "memory",
        "intent",
        "guardrail",
        "human_loop",
        "stream",
        "token",
    ]
    
    # File bắt buộc trong mỗi service
    SERVICE_STRUCTURE = {
        "chat": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["dependencies.py", "handlers.py"],
        },
        "run": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["dependencies.py"],
        },
        "cost": {
            "files": ["__init__.py", "service.py", "models.py", "budget_manager.py", "token_counter.py"],
            "optional": ["alert_manager.py", "cost_calculator.py"],
        },
        "memory": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["dependencies.py"],
        },
        "intent": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["classifier.py"],
        },
        "guardrail": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["validators.py"],
        },
        "human_loop": {
            "files": ["__init__.py", "service.py", "models.py", "policy.py"],
            "optional": ["approval.py"],
        },
        "stream": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["emitter.py"],
        },
        "token": {
            "files": ["__init__.py", "service.py", "models.py"],
            "optional": ["estimator.py"],
        },
    }
    
    # Files cần xóa (legacy)
    LEGACY_FILES = [
        "chat_service.py",
        "run_service.py",
        "cost_service.py",
        "memory_service.py",
        "intent_service.py",
        "guardrail_service.py",
        "human_loop_service.py",
        "human_loop_policy.py",
        "stream_service.py",
        "streamer_service.py",
        "token_service.py",
        "token_estimator.py",
        "events.py",
        "cost_control/",
    ]
    
    # Classes bắt buộc
    REQUIRED_CLASSES = {
        "chat/service.py": ["ChatService"],
        "run/service.py": ["RunService"],
        "cost/service.py": ["CostService"],
        "memory/service.py": ["MemoryService"],
        "intent/service.py": ["IntentService"],
        "guardrail/service.py": ["GuardrailService"],
        "human_loop/service.py": ["HumanLoopService"],
        "stream/service.py": ["StreamService"],
        "token/service.py": ["TokenService"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.services_path = self.root / "src" / "services"
        self.cost_guard_path = self.root / "src" / "cost_guard"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING SERVICES - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Services path: {self.services_path}\n")
        
        if not self.services_path.exists():
            self.result.errors.append("Services directory not found")
            self._print_report()
            return False
        
        # 1. Check cost_guard (should be moved)
        self._check_cost_guard()
        
        # 2. Check legacy files (should be removed)
        self._check_legacy_files()
        
        # 3. Check folder structure
        self._check_folder_structure()
        
        # 4. Check content
        self._collect_py_files()
        self._check_classes()
        self._check_imports()
        self._check_docstrings()
        
        # 5. Check service interfaces
        self._check_service_interfaces()
        
        # 6. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ COST_GUARD CHECK ============
    
    def _check_cost_guard(self):
        """Kiểm tra cost_guard đã được di chuyển vào services/cost/ chưa"""
        print("\n💰 Checking cost_guard...")
        
        cost_guard_exists = self.cost_guard_path.exists()
        cost_service_exists = (self.services_path / "cost").exists()
        
        if cost_guard_exists:
            self.result.errors.append("cost_guard/ still exists! Should move to services/cost/")
            print("  ❌ cost_guard/ exists (should be moved to services/cost/)")
        else:
            print("  ✅ cost_guard/ removed")
        
        if cost_service_exists:
            print("  ✅ services/cost/ exists")
            # Check if it has required files
            cost_files = ["__init__.py", "service.py", "models.py"]
            for f in cost_files:
                if (self.services_path / "cost" / f).exists():
                    print(f"    ✅ cost/{f}")
                else:
                    self.result.warnings.append(f"cost/{f} missing")
                    print(f"    ⚠️ cost/{f} (MISSING)")
        else:
            self.result.errors.append("services/cost/ not found! Need to move cost_guard there")
            print("  ❌ services/cost/ not found")
    
    # ============ LEGACY FILES CHECK ============
    
    def _check_legacy_files(self):
        """Kiểm tra file legacy cần xóa"""
        print("\n🗑️ Checking legacy files...")
        
        for file_pattern in self.LEGACY_FILES:
            path = self.services_path / file_pattern
            if path.exists():
                self.result.warnings.append(f"Legacy file still exists: {file_pattern}")
                print(f"  ⚠️ {file_pattern} (should be removed)")
            else:
                print(f"  ✅ {file_pattern} removed")
    
    # ============ FOLDER STRUCTURE ============
    
    def _check_folder_structure(self):
        """Kiểm tra cấu trúc thư mục services"""
        print("\n📁 Checking folder structure...")
        
        for folder in self.REQUIRED_SERVICE_FOLDERS:
            folder_path = self.services_path / folder
            if folder_path.exists():
                print(f"  ✅ {folder}/")
                
                # Check required files
                structure = self.SERVICE_STRUCTURE.get(folder, {})
                for file_name in structure.get("files", []):
                    file_path = folder_path / file_name
                    if file_path.exists():
                        print(f"    ✅ {file_name}")
                    else:
                        self.result.errors.append(f"Missing {folder}/{file_name}")
                        print(f"    ❌ {file_name} (MISSING)")
                
                for file_name in structure.get("optional", []):
                    file_path = folder_path / file_name
                    if file_path.exists():
                        print(f"    ✅ {file_name} (optional)")
                    else:
                        self.result.info.append(f"Optional: {folder}/{file_name}")
                        print(f"    ℹ️ {file_name} (optional)")
            else:
                self.result.errors.append(f"Missing service folder: {folder}")
                print(f"  ❌ {folder}/ (MISSING)")
    
    # ============ CONTENT CHECKS ============
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong services"""
        self.all_py_files = list(self.services_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in services")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.services_path / file_path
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
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        # Services should not import from cost_guard (after move)
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            if "from src.cost_guard" in content:
                rel_path = str(py_file.relative_to(self.services_path))
                self.result.errors.append(f"Service still imports from cost_guard: {rel_path}")
                print(f"  ❌ {rel_path}: imports from cost_guard")
            else:
                print(f"  ✅ No cost_guard imports")
                break
    
    def _check_docstrings(self):
        """Kiểm tra docstring"""
        print("\n📝 Checking docstrings...")
        
        for service in self.REQUIRED_SERVICE_FOLDERS:
            file_path = self.services_path / service / "service.py"
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                content = f.read()
            
            try:
                tree = ast.parse(content)
                docstring = ast.get_docstring(tree)
                if docstring:
                    print(f"  ✅ {service}/service.py: has docstring")
                else:
                    self.result.warnings.append(f"Missing docstring: {service}/service.py")
                    print(f"  ⚠️ {service}/service.py: no docstring")
            except Exception:
                pass
    
    # ============ SERVICE INTERFACES ============
    
    def _check_service_interfaces(self):
        """Kiểm tra service interfaces"""
        print("\n🔌 Checking service interfaces...")
        
        # Check if services have proper interfaces
        for service in self.REQUIRED_SERVICE_FOLDERS:
            service_path = self.services_path / service / "service.py"
            if not service_path.exists():
                continue
            
            with open(service_path) as f:
                content = f.read()
            
            # Check if service has async methods
            if "async def" in content:
                print(f"  ✅ {service}: has async methods")
            else:
                self.result.warnings.append(f"{service}/service.py has no async methods")
                print(f"  ⚠️ {service}: no async methods")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 SERVICES VALIDATION REPORT")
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
        print(f"📊 SERVICES SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Services are PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Services need some improvements")
        else:
            print("❌ Services need significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "SERVICES_VALIDATION_REPORT.json"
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
        
        # Bonus cho cost_service
        if (self.services_path / "cost" / "service.py").exists():
            score += 0.5
        
        # Bonus cho service folders
        for folder in self.REQUIRED_SERVICE_FOLDERS:
            if (self.services_path / folder).exists():
                score += 0.1
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Services")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = ServicesValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()