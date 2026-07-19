#!/usr/bin/env python3
"""
Validate Services Flow - Chuẩn Production
Kiểm tra services đúng luồng: Interface → Service → Repository → Database
Chạy: python scripts/validate_services_flow.py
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


class ServicesFlowValidator:
    """Validate Services Flow chuẩn production"""
    
    # Service definitions - MỖI SERVICE CÓ ĐẦY ĐỦ CÁC LỚP
    SERVICE_DEFS = {
        "run": {
            "interface": "src/core/interfaces/services/run.py",
            "interface_class": "IRunService",
            "service": "src/services/run/service.py",
            "service_class": "RunService",
            "repository": "src/infrastructure/repositories/run_repo.py",
            "repository_class": "RunRepository",
            "methods": ["create", "get", "update", "list", "delete"],
        },
        "cost": {
            "interface": "src/core/interfaces/services/cost.py",
            "interface_class": "ICostService",
            "service": "src/services/cost/service.py",
            "service_class": "CostService",
            "repository": "src/infrastructure/repositories/cost_repo.py",
            "repository_class": "CostRepository",
            "methods": ["check_budget", "deduct", "get_budget", "track_cost"],
        },
        "memory": {
            "interface": "src/core/interfaces/services/memory.py",
            "interface_class": "IMemoryService",
            "service": "src/services/memory/service.py",
            "service_class": "MemoryService",
            "repository": "src/infrastructure/repositories/memory_repo.py",
            "repository_class": "MemoryRepository",
            "methods": ["store", "retrieve", "delete", "search"],
        },
        "chat": {
            "interface": "src/core/interfaces/services/chat.py",
            "interface_class": "IChatService",
            "service": "src/services/chat/service.py",
            "service_class": "ChatService",
            "repository": "src/infrastructure/repositories/chat_repo.py",
            "repository_class": "ChatRepository",
            "methods": ["process", "get_history", "clear_history"],
        },
        "intent": {
            "interface": "src/core/interfaces/services/intent.py",
            "interface_class": "IIntentService",
            "service": "src/services/intent/service.py",
            "service_class": "IntentService",
            "repository": None,  # Intent không cần repository
            "repository_class": None,
            "methods": ["classify", "get_intent"],
        },
        "guardrail": {
            "interface": "src/core/interfaces/services/guardrail.py",
            "interface_class": "IGuardrailService",
            "service": "src/services/guardrail/service.py",
            "service_class": "GuardrailService",
            "repository": None,
            "repository_class": None,
            "methods": ["check", "validate"],
        },
        "human_loop": {
            "interface": "src/core/interfaces/services/human_loop.py",
            "interface_class": "IHumanLoopService",
            "service": "src/services/human_loop/service.py",
            "service_class": "HumanLoopService",
            "repository": "src/infrastructure/repositories/approval_repo.py",
            "repository_class": "ApprovalRepository",
            "methods": ["request_approval", "get_status", "resolve"],
        },
    }
    
    # Service dependencies (service nào gọi service nào)
    SERVICE_DEPENDENCIES = {
        "chat": ["intent", "run", "cost", "memory", "guardrail", "human_loop"],
        "run": [],
        "cost": [],
        "memory": [],
        "intent": [],
        "guardrail": [],
        "human_loop": ["run"],
    }
    
    # Repository interface required
    REPOSITORY_INTERFACE = "src/core/interfaces/repositories/base.py"
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.src_path = self.root / "src"
        self.result = ValidationResult()
        self.all_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING SERVICES FLOW - PRODUCTION STANDARD")
        print("="*70)
        
        # 1. Check service layers
        self._check_service_layers()
        
        # 2. Check interface definitions
        self._check_interfaces()
        
        # 3. Check service implementations
        self._check_services()
        
        # 4. Check repositories
        self._check_repositories()
        
        # 5. Check dependencies
        self._check_dependencies()
        
        # 6. Check DI (Dependency Injection)
        self._check_dependency_injection()
        
        # 7. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ SERVICE LAYERS ============
    
    def _check_service_layers(self):
        """Kiểm tra các layer của service"""
        print("\n📊 Checking service layers...")
        
        for service_name, defs in self.SERVICE_DEFS.items():
            print(f"\n  📦 {service_name.upper()} Service:")
            
            # Check interface
            interface_path = self.root / defs["interface"]
            if interface_path.exists():
                print(f"    ✅ Interface: {defs['interface']}")
            else:
                self.result.errors.append(f"Missing interface: {defs['interface']}")
                print(f"    ❌ Interface: {defs['interface']} (MISSING)")
            
            # Check service
            service_path = self.root / defs["service"]
            if service_path.exists():
                print(f"    ✅ Service: {defs['service']}")
            else:
                self.result.errors.append(f"Missing service: {defs['service']}")
                print(f"    ❌ Service: {defs['service']} (MISSING)")
            
            # Check repository (if required)
            if defs["repository"]:
                repo_path = self.root / defs["repository"]
                if repo_path.exists():
                    print(f"    ✅ Repository: {defs['repository']}")
                else:
                    self.result.warnings.append(f"Missing repository: {defs['repository']}")
                    print(f"    ⚠️ Repository: {defs['repository']} (MISSING)")
    
    # ============ INTERFACES ============
    
    def _check_interfaces(self):
        """Kiểm tra interface definitions"""
        print("\n🔌 Checking interfaces...")
        
        for service_name, defs in self.SERVICE_DEFS.items():
            interface_path = self.root / defs["interface"]
            if not interface_path.exists():
                continue
            
            with open(interface_path) as f:
                content = f.read()
            
            # Check interface class
            if f"class {defs['interface_class']}" in content:
                print(f"  ✅ {service_name}: {defs['interface_class']} defined")
            else:
                self.result.errors.append(f"Missing class {defs['interface_class']} in {defs['interface']}")
                print(f"  ❌ {service_name}: {defs['interface_class']} NOT found")
            
            # Check abstract methods
            for method in defs["methods"]:
                if f"def {method}" in content or f"async def {method}" in content:
                    print(f"    ✅ {method}()")
                else:
                    self.result.warnings.append(f"Missing abstract method {method} in {defs['interface']}")
                    print(f"    ⚠️ {method}() (MISSING)")
            
            # Check ABC inheritance
            if "ABC" in content:
                print(f"  ✅ {service_name}: uses ABC")
            else:
                self.result.warnings.append(f"{service_name} interface should use ABC")
                print(f"  ⚠️ {service_name}: no ABC")
    
    # ============ SERVICES ============
    
    def _check_services(self):
        """Kiểm tra service implementations"""
        print("\n🏗️ Checking services...")
        
        for service_name, defs in self.SERVICE_DEFS.items():
            service_path = self.root / defs["service"]
            if not service_path.exists():
                continue
            
            with open(service_path) as f:
                content = f.read()
            
            # Check service class
            if f"class {defs['service_class']}" in content:
                print(f"  ✅ {service_name}: {defs['service_class']} defined")
            else:
                self.result.errors.append(f"Missing class {defs['service_class']} in {defs['service']}")
                print(f"  ❌ {service_name}: {defs['service_class']} NOT found")
            
            # Check implements interface
            interface_name = defs['interface_class']
            if interface_name in content:
                print(f"  ✅ {service_name}: implements {interface_name}")
            else:
                self.result.warnings.append(f"{defs['service']} should implement {interface_name}")
                print(f"  ⚠️ {service_name}: does not implement {interface_name}")
            
            # Check constructor has DI
            if "__init__" in content:
                if "repository" in content or "repo" in content:
                    print(f"  ✅ {service_name}: has DI")
                else:
                    self.result.warnings.append(f"{service_name} missing DI in constructor")
                    print(f"  ⚠️ {service_name}: no DI")
            
            # Check async methods
            for method in defs["methods"]:
                if f"async def {method}" in content:
                    print(f"    ✅ {method}() is async")
                elif f"def {method}" in content:
                    self.result.warnings.append(f"{method}() should be async")
                    print(f"    ⚠️ {method}() is sync")
    
    # ============ REPOSITORIES ============
    
    def _check_repositories(self):
        """Kiểm tra repositories"""
        print("\n🗄️ Checking repositories...")
        
        # Check base repository interface
        base_repo_path = self.root / self.REPOSITORY_INTERFACE
        if base_repo_path.exists():
            print(f"  ✅ Base repository interface exists")
        else:
            self.result.warnings.append("Missing base repository interface")
            print(f"  ⚠️ {self.REPOSITORY_INTERFACE} (MISSING)")
        
        for service_name, defs in self.SERVICE_DEFS.items():
            if not defs["repository"]:
                continue
            
            repo_path = self.root / defs["repository"]
            if not repo_path.exists():
                continue
            
            with open(repo_path) as f:
                content = f.read()
            
            # Check repository class
            if f"class {defs['repository_class']}" in content:
                print(f"  ✅ {service_name}: {defs['repository_class']} defined")
            else:
                self.result.errors.append(f"Missing class {defs['repository_class']} in {defs['repository']}")
                print(f"  ❌ {service_name}: {defs['repository_class']} NOT found")
            
            # Check CRUD methods
            crud_methods = ["create", "get", "update", "delete"]
            for method in crud_methods:
                if method in content:
                    print(f"    ✅ {method}()")
                else:
                    self.result.warnings.append(f"Missing {method} in {defs['repository']}")
                    print(f"    ⚠️ {method}() (MISSING)")
    
    # ============ DEPENDENCIES ============
    
    def _check_dependencies(self):
        """Kiểm tra service dependencies"""
        print("\n🔗 Checking service dependencies...")
        
        for service_name, deps in self.SERVICE_DEPENDENCIES.items():
            service_path = self.root / self.SERVICE_DEFS[service_name]["service"]
            if not service_path.exists():
                continue
            
            with open(service_path) as f:
                content = f.read()
            
            print(f"\n  📦 {service_name} depends on:")
            for dep in deps:
                if dep in content:
                    print(f"    ✅ {dep}")
                else:
                    self.result.warnings.append(f"{service_name} should depend on {dep}")
                    print(f"    ⚠️ {dep} (MISSING)")
    
    # ============ DEPENDENCY INJECTION ============
    
    def _check_dependency_injection(self):
        """Kiểm tra dependency injection"""
        print("\n💉 Checking dependency injection...")
        
        # Check if services use DI in __init__
        for service_name, defs in self.SERVICE_DEFS.items():
            service_path = self.root / defs["service"]
            if not service_path.exists():
                continue
            
            with open(service_path) as f:
                content = f.read()
            
            # Check __init__ has parameters (DI)
            if "__init__" in content:
                # Simple check: look for parameters in __init__
                lines = content.split("\n")
                in_init = False
                has_params = False
                
                for line in lines:
                    if "def __init__" in line:
                        in_init = True
                        if "self" in line and "," in line:
                            has_params = True
                        continue
                    if in_init and line.strip().startswith(")"):
                        in_init = False
                        continue
                    if in_init and ":" in line and "self" not in line:
                        has_params = True
                
                if has_params:
                    print(f"  ✅ {service_name}: uses DI")
                else:
                    self.result.warnings.append(f"{service_name} should use DI")
                    print(f"  ⚠️ {service_name}: no DI parameters")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 SERVICES FLOW VALIDATION REPORT")
        print("="*70)
        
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
        print(f"📊 SERVICES FLOW SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Services Flow is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Services Flow needs some improvements")
        else:
            print("❌ Services Flow needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "SERVICES_FLOW_VALIDATION_REPORT.json"
        with open(report_path, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "score": score,
                "passed": not self.result.errors,
                "errors": self.result.errors,
                "warnings": self.result.warnings,
                "info": self.result.info,
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")
    
    def _calculate_score(self) -> float:
        """Tính điểm"""
        score = 10.0
        score -= len(self.result.errors) * 0.5
        score -= len(self.result.warnings) * 0.1
        
        # Bonus cho services có đầy đủ layers
        for defs in self.SERVICE_DEFS.values():
            if (self.root / defs["interface"]).exists():
                score += 0.1
            if (self.root / defs["service"]).exists():
                score += 0.1
            if defs["repository"] and (self.root / defs["repository"]).exists():
                score += 0.1
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Services Flow")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = ServicesFlowValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()