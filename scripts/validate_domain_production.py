#!/usr/bin/env python3
"""
Validate Domain Layer - Chuẩn Production
Kiểm tra toàn bộ domain: entities, value_objects, aggregates, events
Chạy: python scripts/validate_domain_production.py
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


class DomainValidator:
    """Validate Domain Layer chuẩn production"""
    
    # Cấu trúc bắt buộc
    REQUIRED_DOMAINS = {
        "chat": {
            "entities": ["Chat", "Message", "Session"],
            "value_objects": ["MessageId", "SessionId", "ChatStatus"],
            "events": ["ChatCreated", "MessageSent", "ChatCompleted"],
        },
        "agent": {
            "entities": ["Agent", "AgentRun", "AgentResult"],
            "value_objects": ["AgentId", "AgentType", "AgentStatus"],
            "events": ["AgentRegistered", "AgentStarted", "AgentCompleted"],
        },
        "memory": {
            "entities": ["Memory", "MemoryEntry", "MemorySearch"],
            "value_objects": ["MemoryId", "MemoryType", "MemoryTTL"],
            "events": ["MemoryStored", "MemoryRetrieved", "MemoryDeleted"],
        },
        "cost": {
            "entities": ["Cost", "Budget", "Transaction"],
            "value_objects": ["CostId", "BudgetId", "Currency"],
            "events": ["BudgetChecked", "CostDeducted", "BudgetExceeded"],
        },
    }
    
    # File bắt buộc trong mỗi domain
    REQUIRED_FILES = {
        "chat": ["__init__.py", "entities.py", "value_objects.py", "events.py"],
        "agent": ["__init__.py", "entities.py", "value_objects.py", "events.py"],
        "memory": ["__init__.py", "entities.py", "value_objects.py", "events.py"],
        "cost": ["__init__.py", "entities.py", "value_objects.py", "events.py"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.domain_path = self.root / "src" / "domain"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🏛️ VALIDATING DOMAIN LAYER - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Domain path: {self.domain_path}\n")
        
        if not self.domain_path.exists():
            self.result.errors.append("Domain directory not found")
            self._print_report()
            return False
        
        # 1. Structure checks
        self._check_structure()
        
        # 2. File content checks
        self._collect_py_files()
        self._check_entities()
        self._check_value_objects()
        self._check_events()
        
        # 3. Domain specific checks
        self._check_ddd_patterns()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục domain"""
        print("📁 Checking domain structure...")
        
        for domain_name, files in self.REQUIRED_FILES.items():
            domain_dir = self.domain_path / domain_name
            if not domain_dir.exists():
                self.result.errors.append(f"Missing domain: {domain_name}")
                print(f"  ❌ {domain_name}/ (MISSING)")
                continue
            
            print(f"  ✅ {domain_name}/")
            for file_name in files:
                file_path = domain_dir / file_name
                if file_path.exists():
                    print(f"    ✅ {file_name}")
                else:
                    self.result.warnings.append(f"Missing file: {domain_name}/{file_name}")
                    print(f"    ⚠️ {file_name} (MISSING)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong domain"""
        self.all_py_files = list(self.domain_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in domain")
    
    # ============ CONTENT CHECKS ============
    
    def _check_entities(self):
        """Kiểm tra entities"""
        print("\n🏗️ Checking entities...")
        
        for domain_name, domain in self.REQUIRED_DOMAINS.items():
            domain_dir = self.domain_path / domain_name
            entities_file = domain_dir / "entities.py"
            
            if not entities_file.exists():
                continue
            
            with open(entities_file) as f:
                content = f.read()
            
            for entity in domain.get("entities", []):
                if f"class {entity}" in content:
                    print(f"  ✅ {domain_name}: {entity}")
                else:
                    self.result.warnings.append(f"Missing entity {entity} in {domain_name}")
                    print(f"  ⚠️ {domain_name}: {entity} (MISSING)")
    
    def _check_value_objects(self):
        """Kiểm tra value objects"""
        print("\n📐 Checking value objects...")
        
        for domain_name, domain in self.REQUIRED_DOMAINS.items():
            domain_dir = self.domain_path / domain_name
            vo_file = domain_dir / "value_objects.py"
            
            if not vo_file.exists():
                continue
            
            with open(vo_file) as f:
                content = f.read()
            
            for vo in domain.get("value_objects", []):
                if f"class {vo}" in content:
                    print(f"  ✅ {domain_name}: {vo}")
                else:
                    self.result.warnings.append(f"Missing value object {vo} in {domain_name}")
                    print(f"  ⚠️ {domain_name}: {vo} (MISSING)")
    
    def _check_events(self):
        """Kiểm tra events"""
        print("\n📡 Checking events...")
        
        for domain_name, domain in self.REQUIRED_DOMAINS.items():
            domain_dir = self.domain_path / domain_name
            events_file = domain_dir / "events.py"
            
            if not events_file.exists():
                continue
            
            with open(events_file) as f:
                content = f.read()
            
            for event in domain.get("events", []):
                if f"class {event}" in content:
                    print(f"  ✅ {domain_name}: {event}")
                else:
                    self.result.warnings.append(f"Missing event {event} in {domain_name}")
                    print(f"  ⚠️ {domain_name}: {event} (MISSING)")
    
    def _check_ddd_patterns(self):
        """Kiểm tra DDD patterns"""
        print("\n📖 Checking DDD patterns...")
        
        # Check aggregates
        has_aggregate = False
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            if "Aggregate" in content:
                has_aggregate = True
                print(f"  ✅ Found aggregates in {py_file.name}")
                break
        
        if not has_aggregate:
            self.result.info.append("No aggregates found (optional)")
            print("  ℹ️ No aggregates found")
        
        # Check repositories in domain
        has_repo = False
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            if "Repository" in content:
                has_repo = True
                print(f"  ✅ Found repositories in {py_file.name}")
                break
        
        if not has_repo:
            self.result.info.append("No repositories in domain (should be in infrastructure)")
            print("  ℹ️ No repositories in domain (correct for DDD)")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 DOMAIN LAYER VALIDATION REPORT")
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
        print(f"📊 DOMAIN LAYER SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Domain Layer is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Domain Layer needs some improvements")
        else:
            print("❌ Domain Layer needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "DOMAIN_VALIDATION_REPORT.json"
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
        
        # Bonus cho mỗi domain có đủ file
        for domain_name in self.REQUIRED_DOMAINS.keys():
            domain_dir = self.domain_path / domain_name
            if domain_dir.exists():
                score += 0.2
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Domain Layer")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = DomainValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()