#!/usr/bin/env python3
"""
Check All Imports - Kiểm tra toàn bộ import trong src/
Chạy: python scripts/check_all_imports.py
"""

import os
import sys
import ast
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ImportInfo:
    """Thông tin về 1 import"""
    file: str
    line: int
    module: str
    names: List[str]
    is_relative: bool
    is_from: bool
    is_valid: bool = True
    error: Optional[str] = None


@dataclass
class FileImportStatus:
    """Trạng thái import của 1 file"""
    file: str
    total_imports: int = 0
    valid_imports: int = 0
    invalid_imports: int = 0
    imports: List[ImportInfo] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    missing_modules: List[str] = field(default_factory=list)


class ImportChecker:
    """Kiểm tra tất cả imports trong src/"""
    
    def __init__(self, root_dir: str = "."):
        self.root = Path(root_dir).resolve()
        self.src_path = self.root / "src"
        self.results: Dict[str, FileImportStatus] = {}
        self.all_modules: Set[str] = set()
        self.builtins = set(sys.builtin_module_names)
        
        # Modules được phép import (không cần check)
        self.allowed_external = {
            "fastapi", "pydantic", "uvicorn", "sqlalchemy", "asyncpg",
            "redis", "minio", "httpx", "openai", "anthropic",
            "asyncio", "json", "typing", "datetime", "uuid", "time",
            "enum", "dataclasses", "functools", "inspect", "logging",
            "os", "sys", "re", "pathlib", "collections", "abc",
        }
    
    def run(self) -> bool:
        """Chạy kiểm tra toàn bộ"""
        print("\n" + "="*70)
        print("🔍 CHECKING ALL IMPORTS IN src/")
        print("="*70)
        
        if not self.src_path.exists():
            print(f"❌ src/ not found at {self.src_path}")
            return False
        
        # 1. Collect all modules in src/
        self._collect_modules()
        
        # 2. Check all Python files
        self._check_all_files()
        
        # 3. Generate report
        self._print_report()
        
        # 4. Save report
        self._save_report()
        
        return True
    
    def _collect_modules(self):
        """Thu thập tất cả module trong src/"""
        print("\n📦 Collecting modules...")
        
        for py_file in self.src_path.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue
            
            # Convert path to module name
            rel_path = py_file.relative_to(self.src_path)
            module_name = str(rel_path).replace("/", ".").replace("\\", ".").replace(".py", "")
            
            # Skip __init__.py when collecting (they are packages)
            if py_file.name == "__init__.py":
                module_name = module_name.replace(".__init__", "")
            
            self.all_modules.add(module_name)
            
            # Also add parent modules
            parts = module_name.split(".")
            for i in range(1, len(parts)):
                self.all_modules.add(".".join(parts[:i]))
        
        print(f"  Found {len(self.all_modules)} modules")
    
    def _check_all_files(self):
        """Kiểm tra tất cả file Python"""
        print("\n🔍 Checking imports in all files...")
        
        py_files = list(self.src_path.rglob("*.py"))
        total_files = len([f for f in py_files if "__pycache__" not in str(f)])
        
        checked = 0
        for py_file in py_files:
            if "__pycache__" in str(py_file):
                continue
            
            checked += 1
            self._check_file(py_file)
            
            if checked % 50 == 0:
                print(f"  Processed {checked}/{total_files} files...")
        
        print(f"  ✅ Checked {checked} files")
    
    def _check_file(self, file_path: Path):
        """Kiểm tra imports trong 1 file"""
        rel_path = str(file_path.relative_to(self.root))
        status = FileImportStatus(file=rel_path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self._check_import(
                            status,
                            file_path,
                            alias.name,
                            node.lineno,
                            is_from=False
                        )
                
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    names = [alias.name for alias in node.names]
                    self._check_from_import(
                        status,
                        file_path,
                        module,
                        names,
                        node.lineno,
                        node.level > 0
                    )
            
            # Calculate stats
            status.total_imports = len(status.imports)
            status.valid_imports = sum(1 for i in status.imports if i.is_valid)
            status.invalid_imports = status.total_imports - status.valid_imports
            
            # Collect missing modules
            status.missing_modules = list(set([
                i.module for i in status.imports if not i.is_valid
            ]))
            
            self.results[status.file] = status
            
        except SyntaxError as e:
            status.errors.append(f"Syntax error: {e}")
            self.results[status.file] = status
        except Exception as e:
            status.errors.append(f"Error: {e}")
            self.results[status.file] = status
    
    def _check_import(self, status: FileImportStatus, file_path: Path, 
                      module: str, line: int, is_from: bool = False):
        """Kiểm tra 1 import"""
        info = ImportInfo(
            file=str(file_path.relative_to(self.root)),
            line=line,
            module=module,
            names=[],
            is_relative=False,
            is_from=is_from
        )
        
        # Check if valid
        info.is_valid = self._is_valid_import(module, file_path)
        if not info.is_valid:
            info.error = f"Module '{module}' not found"
        
        status.imports.append(info)
    
    def _check_from_import(self, status: FileImportStatus, file_path: Path,
                           module: str, names: List[str], line: int, is_relative: bool):
        """Kiểm tra from ... import"""
        info = ImportInfo(
            file=str(file_path.relative_to(self.root)),
            line=line,
            module=module,
            names=names,
            is_relative=is_relative,
            is_from=True
        )
        
        # Check if valid
        info.is_valid = self._is_valid_import(module, file_path)
        if not info.is_valid:
            info.error = f"Module '{module}' not found"
        
        status.imports.append(info)
    
    def _is_valid_import(self, module: str, file_path: Path) -> bool:
        """Kiểm tra module có tồn tại không"""
        if not module:
            return True  # from . import something is valid
        
        # Check built-in modules
        if module.split(".")[0] in self.builtins:
            return True
        
        # Check allowed external modules
        if module.split(".")[0] in self.allowed_external:
            return True
        
        # Check if it's a relative import
        if module.startswith("."):
            # Relative import - hard to check statically, assume valid
            return True
        
        # Check if module exists in src/
        if module in self.all_modules:
            return True
        
        # Check if module exists as a file
        module_path = module.replace(".", "/")
        if (self.src_path / f"{module_path}.py").exists():
            return True
        if (self.src_path / module_path / "__init__.py").exists():
            return True
        
        return False
    
    def _print_report(self):
        """In báo cáo"""
        print("\n" + "="*70)
        print("📊 IMPORT CHECK REPORT")
        print("="*70)
        
        total_files = len(self.results)
        files_with_errors = [f for f, s in self.results.items() if s.invalid_imports > 0 or s.errors]
        files_with_warnings = [f for f, s in self.results.items() if s.missing_modules]
        
        total_imports = sum(s.total_imports for s in self.results.values())
        total_valid = sum(s.valid_imports for s in self.results.values())
        total_invalid = total_imports - total_valid
        
        print(f"\n📁 Files checked: {total_files}")
        print(f"📦 Total imports: {total_imports}")
        print(f"✅ Valid imports: {total_valid}")
        print(f"❌ Invalid imports: {total_invalid}")
        print(f"⚠️ Files with errors: {len(files_with_errors)}")
        print(f"⚠️ Files with missing modules: {len(files_with_warnings)}")
        
        # Show files with errors
        if files_with_errors:
            print("\n❌ FILES WITH IMPORT ERRORS:")
            print("-"*50)
            for file in sorted(files_with_errors)[:10]:
                status = self.results[file]
                print(f"  ❌ {file}")
                print(f"     Invalid imports: {status.invalid_imports}")
                if status.missing_modules:
                    print(f"     Missing: {', '.join(status.missing_modules[:3])}")
                if status.errors:
                    print(f"     Errors: {', '.join(status.errors)}")
            
            if len(files_with_errors) > 10:
                print(f"  ... and {len(files_with_errors) - 10} more files")
        
        # Show all missing modules
        all_missing = set()
        for status in self.results.values():
            all_missing.update(status.missing_modules)
        
        if all_missing:
            print("\n⚠️ MISSING MODULES (need to create or fix imports):")
            print("-"*50)
            for module in sorted(all_missing)[:20]:
                # Find which files need this module
                files_using = [
                    f for f, s in self.results.items() 
                    if module in s.missing_modules
                ]
                print(f"  ⚠️ {module}")
                print(f"     Used by: {len(files_using)} files")
            
            if len(all_missing) > 20:
                print(f"  ... and {len(all_missing) - 20} more modules")
        
        # Summary
        print("\n" + "-"*50)
        if total_invalid == 0 and not files_with_errors:
            print("✅ ALL IMPORTS ARE VALID!")
        elif total_invalid > 0:
            print(f"❌ {total_invalid} invalid imports found. Please fix them.")
        else:
            print("⚠️ Some files have errors. Please check the report.")
        
        print("="*70)
    
    def _save_report(self):
        """Lưu báo cáo"""
        report_path = self.root / "IMPORT_CHECK_REPORT.json"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_files": len(self.results),
            "total_imports": sum(s.total_imports for s in self.results.values()),
            "valid_imports": sum(s.valid_imports for s in self.results.values()),
            "invalid_imports": sum(s.invalid_imports for s in self.results.values()),
            "files_with_errors": [
                {
                    "file": file,
                    "invalid_imports": s.invalid_imports,
                    "missing_modules": s.missing_modules,
                    "errors": s.errors
                }
                for file, s in self.results.items()
                if s.invalid_imports > 0 or s.errors
            ],
            "all_missing_modules": list(set(
                m for s in self.results.values() for m in s.missing_modules
            ))
        }
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Report saved: {report_path}")
    
    def fix_common_imports(self):
        """Tự động fix các import phổ biến"""
        print("\n🔧 Attempting to fix common imports...")
        
        fixes = []
        
        # Map old import -> new import
        import_fixes = {
            "src.services.guardrail_service": "src.services.guardrail_service",
            "src.services.human_loop_service": "src.services.human_loop_service",
            "src.services.intent_service": "src.services.intent_service",
            "src.services.memory_service": "src.services.memory_service",
            "src.services.cost_service": "src.services.cost_service",
            "src.services.run_service": "src.services.run_service",
            "src.utils.rate_limiter": "src.utils.rate_limiter",
            "src.utils.idempotency": "src.utils.idempotency",
            "src.shared.exceptions": "src.shared.exceptions",
        }
        
        # Actually we just report what needs to be fixed
        print("  ℹ️ Please create the following missing modules:")
        all_missing = set()
        for status in self.results.values():
            all_missing.update(status.missing_modules)
        
        for module in sorted(all_missing):
            print(f"    - {module}")
        
        print("\n  💡 Run: 'python scripts/create_missing_modules.py' to create them")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Check all imports")
    parser.add_argument("--root", default=".", help="Root directory")
    parser.add_argument("--fix", action="store_true", help="Try to fix common issues")
    args = parser.parse_args()
    
    checker = ImportChecker(args.root)
    checker.run()
    
    if args.fix:
        checker.fix_common_imports()


if __name__ == "__main__":
    main()