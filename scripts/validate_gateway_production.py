#!/usr/bin/env python3
"""
Validate Gateway - Chuẩn Production
Kiểm tra toàn bộ gateway: app, routes, middleware, DI, security
Chạy: python scripts/validate_gateway_production.py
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


class GatewayValidator:
    """Validate Gateway Layer chuẩn production"""
    
    # Cấu trúc bắt buộc
    REQUIRED_FILES = [
        "__init__.py",
        "app.py",
    ]
    
    REQUIRED_ROUTES = [
        "routes/__init__.py",
        "routes/v1/__init__.py",
        "routes/v1/chat.py",
        "routes/v1/health.py",
        "routes/v1/metrics.py",
        "routes/v1/stream.py",
    ]
    
    REQUIRED_MIDDLEWARE = [
        "middleware/__init__.py",
        "middleware/auth.py",
        "middleware/rate_limit.py",
        "middleware/logging.py",
        "middleware/tracing.py",
    ]
    
    REQUIRED_ENVIRONMENTS = [
        "environments/__init__.py",
        "environments/base.py",
        "environments/development.py",
        "environments/staging.py",
        "environments/production.py",
    ]
    
    REQUIRED_DEPENDENCIES = [
        "dependencies/__init__.py",
        "dependencies/container.py",
    ]
    
    # Routes cần có
    REQUIRED_ENDPOINTS = {
        "/api/v1/chat": ["POST"],
        "/api/v1/health": ["GET"],
        "/api/v1/metrics": ["GET"],
        "/api/v1/stream/{run_id}": ["GET"],
    }
    
    # Methods bắt buộc trong app
    REQUIRED_APP_METHODS = ["create_app", "get_app"]
    
    # Middleware classes
    REQUIRED_MIDDLEWARE_CLASSES = {
        "middleware/auth.py": ["AuthMiddleware"],
        "middleware/rate_limit.py": ["RateLimitMiddleware"],
        "middleware/logging.py": ["LoggingMiddleware"],
        "middleware/tracing.py": ["TracingMiddleware"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.gateway_path = self.root / "src" / "gateway"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🌐 VALIDATING GATEWAY - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Gateway path: {self.gateway_path}\n")
        
        if not self.gateway_path.exists():
            self.result.errors.append("Gateway directory not found")
            self._print_report()
            return False
        
        # 1. Structure checks
        self._check_structure()
        
        # 2. File content checks
        self._collect_py_files()
        self._check_app()
        self._check_routes()
        self._check_middleware()
        self._check_environments()
        self._check_dependencies()
        
        # 3. Security checks
        self._check_security()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục và file"""
        print("📁 Checking gateway structure...")
        
        # Check required files
        for file_name in self.REQUIRED_FILES:
            file_path = self.gateway_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing file: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
        
        # Check routes
        print("\n📄 Checking routes...")
        for file_name in self.REQUIRED_ROUTES:
            file_path = self.gateway_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.errors.append(f"Missing route: {file_name}")
                print(f"  ❌ {file_name} (MISSING)")
        
        # Check middleware
        print("\n🛡️ Checking middleware...")
        for file_name in self.REQUIRED_MIDDLEWARE:
            file_path = self.gateway_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.warnings.append(f"Missing middleware: {file_name}")
                print(f"  ⚠️ {file_name} (MISSING - recommended)")
        
        # Check environments
        print("\n⚙️ Checking environments...")
        for file_name in self.REQUIRED_ENVIRONMENTS:
            file_path = self.gateway_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.warnings.append(f"Missing environment: {file_name}")
                print(f"  ⚠️ {file_name} (MISSING - recommended)")
        
        # Check dependencies
        print("\n📦 Checking dependencies...")
        for file_name in self.REQUIRED_DEPENDENCIES:
            file_path = self.gateway_path / file_name
            if file_path.exists():
                print(f"  ✅ {file_name}")
            else:
                self.result.warnings.append(f"Missing dependencies: {file_name}")
                print(f"  ⚠️ {file_name} (MISSING - recommended)")
    
    def _collect_py_files(self):
        """Thu thập tất cả file .py trong gateway"""
        self.all_py_files = list(self.gateway_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in gateway")
    
    # ============ APP CHECKS ============
    
    def _check_app(self):
        """Kiểm tra app.py"""
        print("\n🚀 Checking app.py...")
        
        app_path = self.gateway_path / "app.py"
        if not app_path.exists():
            self.result.errors.append("app.py not found")
            return
        
        with open(app_path) as f:
            content = f.read()
        
        # Check FastAPI
        if "FastAPI" in content:
            print("  ✅ Uses FastAPI")
        else:
            self.result.errors.append("app.py does not use FastAPI")
            print("  ❌ No FastAPI found")
        
        # Check create_app function
        if "def create_app" in content:
            print("  ✅ create_app() defined")
        else:
            self.result.errors.append("create_app() not found")
            print("  ❌ create_app() NOT found")
        
        # Check app instance
        if "app = " in content:
            print("  ✅ app instance created")
        else:
            self.result.warnings.append("No app instance found")
            print("  ⚠️ No app instance")
        
        # Check CORS
        if "CORSMiddleware" in content:
            print("  ✅ CORS configured")
        else:
            self.result.warnings.append("CORS not configured")
            print("  ⚠️ No CORS")
    
    # ============ ROUTES CHECKS ============
    
    def _check_routes(self):
        """Kiểm tra routes"""
        print("\n🛤️ Checking routes...")
        
        # Check each route file
        for route_file in self.REQUIRED_ROUTES:
            if "v1/" not in route_file:
                continue
            
            file_path = self.gateway_path / route_file
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                content = f.read()
            
            # Check router
            if "APIRouter" in content:
                print(f"  ✅ {route_file}: has APIRouter")
            else:
                self.result.warnings.append(f"{route_file}: missing APIRouter")
                print(f"  ⚠️ {route_file}: no APIRouter")
            
            # Check route definitions
            if "@router" in content or "@app" in content:
                print(f"  ✅ {route_file}: has route definitions")
            else:
                self.result.warnings.append(f"{route_file}: no route definitions")
                print(f"  ⚠️ {route_file}: no routes")
    
    # ============ MIDDLEWARE CHECKS ============
    
    def _check_middleware(self):
        """Kiểm tra middleware"""
        print("\n🛡️ Checking middleware...")
        
        for file_path, classes in self.REQUIRED_MIDDLEWARE_CLASSES.items():
            full_path = self.gateway_path / file_path
            if not full_path.exists():
                continue
            
            with open(full_path) as f:
                content = f.read()
            
            for cls in classes:
                if f"class {cls}" in content:
                    print(f"  ✅ {file_path}: {cls}")
                else:
                    self.result.warnings.append(f"Missing {cls} in {file_path}")
                    print(f"  ⚠️ {file_path}: {cls} (MISSING)")
    
    # ============ ENVIRONMENTS CHECKS ============
    
    def _check_environments(self):
        """Kiểm tra environments"""
        print("\n⚙️ Checking environments...")
        
        env_path = self.gateway_path / "environments"
        if not env_path.exists():
            return
        
        # Check each environment
        env_files = ["base.py", "development.py", "staging.py", "production.py"]
        for env_file in env_files:
            file_path = env_path / env_file
            if file_path.exists():
                with open(file_path) as f:
                    content = f.read()
                if "class" in content:
                    print(f"  ✅ {env_file}: config class defined")
                else:
                    self.result.warnings.append(f"{env_file}: no config class")
                    print(f"  ⚠️ {env_file}: no config class")
            else:
                self.result.warnings.append(f"Missing {env_file}")
                print(f"  ⚠️ {env_file} (MISSING)")
    
    # ============ DEPENDENCIES CHECKS ============
    
    def _check_dependencies(self):
        """Kiểm tra DI container"""
        print("\n📦 Checking dependencies...")
        
        container_path = self.gateway_path / "dependencies" / "container.py"
        if not container_path.exists():
            self.result.warnings.append("DI container not found")
            print("  ⚠️ container.py not found")
            return
        
        with open(container_path) as f:
            content = f.read()
        
        # Check container class
        if "class Container" in content:
            print("  ✅ Container class defined")
        else:
            self.result.warnings.append("Container class not found")
            print("  ⚠️ Container class not found")
        
        # Check dependency functions
        if "def get_" in content:
            print("  ✅ Dependency functions defined")
        else:
            self.result.warnings.append("No dependency functions found")
            print("  ⚠️ No dependency functions")
    
    # ============ SECURITY CHECKS ============
    
    def _check_security(self):
        """Kiểm tra security"""
        print("\n🔐 Checking security...")
        
        # Check auth middleware
        auth_path = self.gateway_path / "middleware" / "auth.py"
        if auth_path.exists():
            with open(auth_path) as f:
                content = f.read()
            
            if "APIKey" in content or "api_key" in content.lower():
                print("  ✅ API Key authentication configured")
            else:
                self.result.warnings.append("No API key authentication found")
                print("  ⚠️ No API key auth")
        else:
            self.result.warnings.append("Auth middleware missing")
            print("  ⚠️ Auth middleware missing")
        
        # Check rate limiting
        rate_limit_path = self.gateway_path / "middleware" / "rate_limit.py"
        if rate_limit_path.exists():
            print("  ✅ Rate limiting configured")
        else:
            self.result.warnings.append("Rate limiting not configured")
            print("  ⚠️ Rate limiting missing")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 GATEWAY VALIDATION REPORT")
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
        print(f"📊 GATEWAY SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Gateway is PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Gateway needs some improvements")
        else:
            print("❌ Gateway needs significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "GATEWAY_VALIDATION_REPORT.json"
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
        
        # Bonus cho các tính năng
        if (self.gateway_path / "middleware" / "auth.py").exists():
            score += 0.3
        if (self.gateway_path / "middleware" / "rate_limit.py").exists():
            score += 0.3
        if (self.gateway_path / "environments" / "production.py").exists():
            score += 0.3
        if (self.gateway_path / "dependencies" / "container.py").exists():
            score += 0.3
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Gateway")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = GatewayValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()