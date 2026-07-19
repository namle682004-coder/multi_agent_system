#!/usr/bin/env python3
"""
Validate Adapters - Chuẩn Production
Kiểm tra toàn bộ adapters: llm, search, storage, vector
Chạy: python scripts/validate_adapters_production.py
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


class AdaptersValidator:
    """Validate Adapters Layer chuẩn production"""
    
    # Cấu trúc bắt buộc
    REQUIRED_STRUCTURE = {
        "llm": {
            "files": ["__init__.py", "openai_adapter.py"],
            "optional": ["anthropic_adapter.py", "ollama_adapter.py", "base.py"],
        },
        "search": {
            "files": ["__init__.py"],
            "optional": ["tavily_adapter.py", "google_adapter.py", "serpapi_adapter.py"],
        },
        "storage": {
            "files": ["__init__.py"],
            "optional": ["minio_adapter.py", "s3_adapter.py"],
        },
        "vector": {
            "files": ["__init__.py"],
            "optional": ["qdrant_adapter.py", "pinecone_adapter.py", "chroma_adapter.py"],
        },
    }
    
    # Interface definition bắt buộc
    REQUIRED_INTERFACES = {
        "llm": ["ILLMProvider"],
        "search": ["ISearchProvider"],
        "storage": ["IStorageProvider"],
        "vector": ["IVectorProvider"],
    }
    
    # Methods bắt buộc trong adapters
    REQUIRED_METHODS = {
        "llm/openai_adapter.py": ["chat", "chat_with_tools"],
        "llm/anthropic_adapter.py": ["chat", "chat_with_tools"],
        "search/tavily_adapter.py": ["search", "search_with_context"],
        "search/google_adapter.py": ["search", "get_results"],
        "storage/minio_adapter.py": ["upload", "download", "delete", "list"],
        "vector/qdrant_adapter.py": ["search", "insert", "delete", "update"],
    }
    
    # Class bắt buộc
    REQUIRED_CLASSES = {
        "llm/openai_adapter.py": ["OpenAIAdapter"],
        "llm/anthropic_adapter.py": ["AnthropicAdapter"],
        "search/tavily_adapter.py": ["TavilyAdapter"],
        "storage/minio_adapter.py": ["MinIOAdapter"],
        "vector/qdrant_adapter.py": ["QdrantAdapter"],
    }
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.adapters_path = self.root / "src" / "adapters"
        self.result = ValidationResult()
        self.all_py_files = []
    
    def validate(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔌 VALIDATING ADAPTERS - PRODUCTION STANDARD")
        print("="*70)
        print(f"📂 Adapters path: {self.adapters_path}\n")
        
        if not self.adapters_path.exists():
            self.result.errors.append("Adapters directory not found")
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
        self._check_interfaces()
        
        # 3. Adapter specific checks
        self._check_llm_adapters()
        self._check_search_adapters()
        self._check_storage_adapters()
        self._check_vector_adapters()
        
        # 4. Print report
        self._print_report()
        
        return self.result.passed
    
    # ============ STRUCTURE CHECKS ============
    
    def _check_structure(self):
        """Kiểm tra cấu trúc thư mục"""
        print("📁 Checking directory structure...")
        
        for folder, config in self.REQUIRED_STRUCTURE.items():
            folder_path = self.adapters_path / folder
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
        """Thu thập tất cả file .py trong adapters"""
        self.all_py_files = list(self.adapters_path.rglob("*.py"))
        self.all_py_files = [f for f in self.all_py_files if "__pycache__" not in str(f)]
        print(f"\n📊 Found {len(self.all_py_files)} Python files in adapters")
    
    # ============ CONTENT CHECKS ============
    
    def _check_imports(self):
        """Kiểm tra imports"""
        print("\n🔍 Checking imports...")
        
        # Adapters nên import từ core/interfaces
        required_imports = [
            "from src.core.interfaces",
        ]
        
        for py_file in self.all_py_files:
            with open(py_file) as f:
                content = f.read()
            
            # Check if imports from core/interfaces
            has_interface_import = any(
                imp in content for imp in required_imports
            )
            
            if has_interface_import:
                rel_path = str(py_file.relative_to(self.adapters_path))
                print(f"  ✅ {rel_path}: imports from core/interfaces")
            else:
                # Only warn for adapter files (not __init__.py)
                if py_file.name != "__init__.py":
                    rel_path = str(py_file.relative_to(self.adapters_path))
                    self.result.warnings.append(f"{rel_path}: missing core/interfaces import")
                    print(f"  ⚠️ {rel_path}: no core/interfaces import")
    
    def _check_classes(self):
        """Kiểm tra class định nghĩa"""
        print("\n🏗️ Checking classes...")
        
        for file_path, classes in self.REQUIRED_CLASSES.items():
            full_path = self.adapters_path / file_path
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
            full_path = self.adapters_path / file_path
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
            "llm/openai_adapter.py",
            "search/tavily_adapter.py",
            "storage/minio_adapter.py",
            "vector/qdrant_adapter.py",
        ]
        
        for file_path in important_files:
            full_path = self.adapters_path / file_path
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
    
    def _check_interfaces(self):
        """Kiểm tra interface định nghĩa"""
        print("\n🔌 Checking interfaces...")
        
        # Check if adapters implement interfaces
        for category, interfaces in self.REQUIRED_INTERFACES.items():
            for interface in interfaces:
                # Find files that implement this interface
                found = False
                for py_file in self.all_py_files:
                    with open(py_file) as f:
                        content = f.read()
                    if interface in content:
                        found = True
                        print(f"  ✅ {interface}: implemented in {py_file.name}")
                        break
                
                if not found:
                    self.result.warnings.append(f"Interface {interface} not implemented")
                    print(f"  ⚠️ {interface}: NOT IMPLEMENTED")
    
    # ============ SPECIFIC CHECKS ============
    
    def _check_llm_adapters(self):
        """Kiểm tra LLM adapters"""
        print("\n🤖 Checking LLM adapters...")
        
        llm_path = self.adapters_path / "llm"
        if not llm_path.exists():
            return
        
        openai_file = llm_path / "openai_adapter.py"
        if openai_file.exists():
            with open(openai_file) as f:
                content = f.read()
            
            if "openai" in content.lower():
                print("  ✅ OpenAI adapter: OK")
            else:
                self.result.warnings.append("openai_adapter.py missing OpenAI import")
                print("  ⚠️ openai_adapter.py: no OpenAI import")
        else:
            self.result.info.append("openai_adapter.py not found")
            print("  ℹ️ openai_adapter.py not found")
        
        # Check for base adapter
        base_file = llm_path / "base.py"
        if base_file.exists():
            print("  ✅ base.py: exists (good practice)")
        else:
            self.result.info.append("base.py not found (optional)")
            print("  ℹ️ base.py not found")
    
    def _check_search_adapters(self):
        """Kiểm tra Search adapters"""
        print("\n🔍 Checking Search adapters...")
        
        search_path = self.adapters_path / "search"
        if not search_path.exists():
            return
        
        tavily_file = search_path / "tavily_adapter.py"
        if tavily_file.exists():
            with open(tavily_file) as f:
                content = f.read()
            
            if "tavily" in content.lower():
                print("  ✅ Tavily adapter: OK")
            else:
                self.result.warnings.append("tavily_adapter.py missing Tavily import")
                print("  ⚠️ tavily_adapter.py: no Tavily import")
        else:
            self.result.info.append("tavily_adapter.py not found")
            print("  ℹ️ tavily_adapter.py not found")
    
    def _check_storage_adapters(self):
        """Kiểm tra Storage adapters"""
        print("\n💾 Checking Storage adapters...")
        
        storage_path = self.adapters_path / "storage"
        if not storage_path.exists():
            return
        
        minio_file = storage_path / "minio_adapter.py"
        if minio_file.exists():
            with open(minio_file) as f:
                content = f.read()
            
            if "minio" in content.lower():
                print("  ✅ MinIO adapter: OK")
            else:
                self.result.warnings.append("minio_adapter.py missing MinIO import")
                print("  ⚠️ minio_adapter.py: no MinIO import")
        else:
            self.result.info.append("minio_adapter.py not found")
            print("  ℹ️ minio_adapter.py not found")
    
    def _check_vector_adapters(self):
        """Kiểm tra Vector adapters"""
        print("\n📐 Checking Vector adapters...")
        
        vector_path = self.adapters_path / "vector"
        if not vector_path.exists():
            return
        
        qdrant_file = vector_path / "qdrant_adapter.py"
        if qdrant_file.exists():
            with open(qdrant_file) as f:
                content = f.read()
            
            if "qdrant" in content.lower():
                print("  ✅ Qdrant adapter: OK")
            else:
                self.result.warnings.append("qdrant_adapter.py missing Qdrant import")
                print("  ⚠️ qdrant_adapter.py: no Qdrant import")
        else:
            self.result.info.append("qdrant_adapter.py not found")
            print("  ℹ️ qdrant_adapter.py not found")
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo cuối cùng"""
        print("\n" + "="*70)
        print("📊 ADAPTERS VALIDATION REPORT")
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
        print(f"📊 ADAPTERS SCORE: {score}/10")
        
        if score >= 9:
            print("🏆 Adapters are PRODUCTION READY!")
        elif score >= 7:
            print("⚠️ Adapters need some improvements")
        else:
            print("❌ Adapters need significant work")
        
        print("="*70)
        
        # Save report
        report_path = self.root / "ADAPTERS_VALIDATION_REPORT.json"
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
        
        # Bonus cho adapters đã có
        if (self.adapters_path / "llm" / "openai_adapter.py").exists():
            score += 0.5
        if (self.adapters_path / "search" / "tavily_adapter.py").exists():
            score += 0.3
        if (self.adapters_path / "storage" / "minio_adapter.py").exists():
            score += 0.3
        if (self.adapters_path / "vector" / "qdrant_adapter.py").exists():
            score += 0.3
        
        return round(max(0, min(10, score)), 1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Validate Adapters")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    validator = AdaptersValidator(args.root)
    validator.validate()


if __name__ == "__main__":
    main()