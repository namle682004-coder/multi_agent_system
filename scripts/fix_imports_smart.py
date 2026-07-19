#!/usr/bin/env python3
"""
Tự động sửa imports - Kiểm tra và sửa đúng mapping
Chạy: python scripts/fix_imports_smart.py
"""

import os
import re
import sys
import ast
import json
from pathlib import Path
from typing import Dict, List, Tuple, Set, Optional
from datetime import datetime


class SmartImportFixer:
    """Tự động sửa imports dựa trên file structure thực tế"""
    
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()
        self.src_path = self.root / "src"
        self.fixed_count = 0
        self.error_files = []
        self.missing_modules = set()
        
        # Map import cũ -> import mới (dựa trên structure thực tế)
        self.mapping = self._build_mapping()
    
    def _build_mapping(self) -> Dict[str, str]:
        """Xây dựng mapping dựa trên file structure thực tế"""
        
        # Scan src để tìm các module có sẵn
        available_modules = set()
        for py_file in self.src_path.rglob("*.py"):
            if "__pycache__" not in str(py_file):
                rel_path = str(py_file.relative_to(self.src_path))
                rel_path = rel_path.replace("/", ".").replace("\\", ".").replace(".py", "")
                available_modules.add(rel_path)
                # Thêm parent modules
                parts = rel_path.split(".")
                for i in range(1, len(parts)):
                    available_modules.add(".".join(parts[:i]))
        
        # Mapping dựa trên structure
        mapping = {
            # Core
            r"from src\.core\.base_agent": "from src.agents.base",
            r"from src\.core\.base_tool": "from src.agents.base_tool",
            r"from src\.core\.base_memory": "from src.agents.base_memory",
            r"from src\.core\.base_worker": "from src.agents.base_worker",
            
            r"from src\.orchestrator": "from src.core",
            r"from src\.planning": "from src.core",
            r"from src\.parallel": "from src.core",
            r"from src\.message_bus": "from src.core",
            
            # Infrastructure
            r"from src\.clients": "from src.infrastructure.clients",
            r"from src\.memory\.backends": "from src.infrastructure.storage",
            
            # Services
            r"from src\.human_loop": "from src.services.human_loop",
            r"from src\.streaming": "from src.services.stream",
            r"from src\.cost_guard": "from src.services.cost",
            
            # Shared utils
            r"from src\.utils\.logger": "from src.shared.utils.logger",
            r"from src\.utils\.retry": "from src.shared.utils.retry",
            r"from src\.utils\.rate_limiter": "from src.shared.utils.rate_limiter",
            r"from src\.utils\.circuit_breaker": "from src.shared.utils.circuit_breaker",
            r"from src\.utils\.idempotency": "from src.shared.utils.idempotency",
            r"from src\.utils\.tracing": "from src.observability.tracing",
            r"from src\.utils\.metrics": "from src.observability.metrics",
            
            # Interfac
            r"from src\.core\.interfaces\.agent": "from src.core.interfaces.agent",
            r"from src\.core\.interfaces\.memory": "from src.core.interfaces.memory",
        }
        
        # Thêm mapping từ file structure thực tế
        if "src.services.chat.service" in available_modules:
            mapping[r"from src\.services\.chat"] = "from src.services.chat"
        if "src.services.run.service" in available_modules:
            mapping[r"from src\.services\.run"] = "from src.services.run"
        if "src.services.cost.service" in available_modules:
            mapping[r"from src\.services\.cost"] = "from src.services.cost"
        
        return mapping
    
    def _get_available_modules(self) -> Set[str]:
        """Lấy tất cả module có sẵn trong src"""
        modules = set()
        for py_file in self.src_path.rglob("*.py"):
            if "__pycache__" not in str(py_file):
                rel_path = str(py_file.relative_to(self.src_path))
                rel_path = rel_path.replace("/", ".").replace("\\", ".").replace(".py", "")
                modules.add(rel_path)
                # Parent modules
                parts = rel_path.split(".")
                for i in range(1, len(parts)):
                    modules.add(".".join(parts[:i]))
        return modules
    
    def _analyze_import(self, import_str: str) -> Tuple[str, bool]:
        """Phân tích import và kiểm tra có tồn tại không"""
        # Thử tìm import trong mapping
        for pattern, replacement in self.mapping.items():
            if re.search(pattern, import_str):
                new_import = re.sub(pattern, replacement, import_str)
                return new_import, True
        
        # Thử tìm import thực tế
        import_path = import_str.replace("from ", "").replace("import", "").strip().split()[0] if "from" in import_str else ""
        if import_path:
            import_path = import_path.replace("src.", "").replace(".", "/")
            if (self.src_path / import_path).exists() or (self.src_path / f"{import_path}.py").exists():
                return import_str, True
        
        return import_str, False
    
    def fix_file(self, file_path: Path) -> bool:
        """Fix imports trong 1 file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original = content
            fixed_lines = []
            changed = False
            
            for line in content.split('\n'):
                new_line = line
                # Kiểm tra import
                if line.strip().startswith('from ') or line.strip().startswith('import '):
                    for pattern, replacement in self.mapping.items():
                        if re.search(pattern, line):
                            new_line = re.sub(pattern, replacement, line)
                            if new_line != line:
                                changed = True
                                break
                
                fixed_lines.append(new_line)
            
            if changed:
                new_content = '\n'.join(fixed_lines)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                return True
            
            return False
            
        except Exception as e:
            self.error_files.append(f"{file_path}: {e}")
            return False
    
    def run(self):
        """Chạy fixer"""
        print("\n" + "="*70)
        print("🔧 SMART IMPORT FIXER")
        print("="*70)
        
        # 1. Phân tích
        print("\n📊 Phân tích modules...")
        modules = self._get_available_modules()
        print(f"  Found {len(modules)} modules")
        
        # 2. Tìm file cần fix
        print("\n🔍 Scanning for import issues...")
        py_files = list(self.src_path.rglob("*.py"))
        py_files = [f for f in py_files if "__pycache__" not in str(f)]
        
        total_files = len(py_files)
        print(f"  Found {total_files} Python files")
        
        # 3. Fix từng file
        print("\n🔧 Fixing imports...")
        fixed_files = []
        
        for i, py_file in enumerate(py_files):
            if self.fix_file(py_file):
                rel_path = str(py_file.relative_to(self.root))
                fixed_files.append(rel_path)
                print(f"  ✅ Fixed: {rel_path}")
            
            if (i + 1) % 50 == 0:
                print(f"  Processed {i + 1}/{total_files} files...")
        
        # 4. Report
        print("\n" + "="*70)
        print("📊 REPORT")
        print("="*70)
        print(f"✅ Fixed: {len(fixed_files)} files")
        print(f"❌ Errors: {len(self.error_files)} files")
        
        if self.error_files:
            print("\n⚠️ Error files:")
            for f in self.error_files[:10]:
                print(f"  - {f}")
            if len(self.error_files) > 10:
                print(f"  ... and {len(self.error_files) - 10} more")
        
        if fixed_files:
            print("\n📋 Fixed files:")
            for f in fixed_files[:20]:
                print(f"  ✅ {f}")
            if len(fixed_files) > 20:
                print(f"  ... and {len(fixed_files) - 20} more")
        
        print("\n" + "="*70)
        print("✅ Done!")
        print("="*70)
        
        # Save report
        report_path = self.root / "IMPORT_FIX_REPORT.json"
        with open(report_path, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "total_files": total_files,
                "fixed_files": len(fixed_files),
                "errors": len(self.error_files),
                "fixed_list": fixed_files,
                "error_list": self.error_files,
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Smart import fixer")
    parser.add_argument("--root", default=".", help="Root directory")
    args = parser.parse_args()
    
    fixer = SmartImportFixer(args.root)
    fixer.run()
    
    print("\n💡 Next steps:")
    print("  1. Run: python scripts/check_all_imports.py")
    print("  2. Fix remaining issues manually")
    print("  3. Run: python -m uvicorn src.gateway.app:app --host 0.0.0.0 --port 8000 --reload")


if __name__ == "__main__":
    main()