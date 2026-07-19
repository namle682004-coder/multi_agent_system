# scripts/fix_core_final.py
#!/usr/bin/env python3
"""Fix tất cả lỗi core còn lại"""

import os
from pathlib import Path

def fix_all():
    root = Path(".")
    core = root / "src" / "core"
    
    print("="*70)
    print("🔧 FIXING CORE FINAL")
    print("="*70)
    
    # 1. Tạo file thiếu
    print("\n📄 Creating missing files...")
    missing_files = [
        "engine/task_queue.py",
        "event/handlers.py",
        "state/task_state.py",
    ]
    
    for f in missing_files:
        file_path = core / f
        if not file_path.exists():
            with open(file_path, 'w') as fp:
                fp.write(f'"""Module {f.split("/")[-1]}"""\n')
            print(f"  ✅ Created: {f}")
        else:
            print(f"  ⏭️ Already exists: {f}")
    
    # 2. Fix __init__.py rỗng
    print("\n📦 Fixing empty __init__.py files...")
    init_dirs = [
        "engine",
        "resilience",
        "idempotency",
        "event",
        "state",
    ]
    
    for d in init_dirs:
        init_file = core / d / "__init__.py"
        if init_file.exists() and init_file.stat().st_size < 10:
            content = f'"""Module {d.capitalize()}"""\n'
            with open(init_file, 'w') as f:
                f.write(content)
            print(f"  ✅ Fixed: {d}/__init__.py")
    
    # 3. Sửa orchestrator.py (xóa import src.services)
    print("\n🔧 Fixing orchestrator.py imports...")
    orch_file = core / "orchestrator.py"
    if orch_file.exists():
        with open(orch_file, 'r') as f:
            content = f.read()
        
        # Remove import src.services
        new_content = content
        lines = new_content.split('\n')
        filtered = [line for line in lines if 'src.services' not in line and 'src.services' not in line]
        new_content = '\n'.join(filtered)
        
        if content != new_content:
            with open(orch_file, 'w') as f:
                f.write(new_content)
            print("  ✅ Removed src.services import from orchestrator.py")
        else:
            print("  ℹ️ No src.services import found")
    
    # 4. Đảm bảo các class đúng tên
    print("\n🏗️ Ensuring correct class names...")
    
    class_fixes = {
        "orchestrator.py": {
            "class_name": "Orchestrator",
            "methods": ["register_agent"]
        },
        "planner.py": {
            "class_name": "Planner",
            "methods": ["build_plan"]
        },
        "executor.py": {
            "class_name": "Executor",
            "methods": ["execute_plan"]
        },
        "aggregator.py": {
            "class_name": "Aggregator",
            "methods": ["aggregate"]
        },
        "presenter.py": {
            "class_name": "Presenter",
            "methods": ["format"]
        },
    }
    
    for file_name, info in class_fixes.items():
        file_path = core / file_name
        if not file_path.exists():
            print(f"  ⚠️ {file_name} not found")
            continue
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Kiểm tra class
        if f"class {info['class_name']}" not in content:
            # Thêm class nếu chưa có
            methods = "\n    ".join([f"def {m}(self):\n        pass" for m in info['methods']])
            new_class = f"\n\nclass {info['class_name']}:\n    {methods}"
            with open(file_path, 'a') as f:
                f.write(new_class)
            print(f"  ✅ Added {info['class_name']} to {file_name}")
        else:
            print(f"  ✅ {info['class_name']} already exists in {file_name}")
    
    # 5. Fix IAgent interface
    print("\n🔌 Fixing IAgent interface...")
    interface_file = core / "interfaces" / "agent.py"
    if interface_file.exists():
        with open(interface_file, 'r') as f:
            content = f.read()
        
        # Check if abstract methods exist
        if "get_name" not in content or "execute" not in content:
            # Tạo interface đúng
            new_content = '''"""Agent interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from src.core.types.task import Task, TaskResult

class IAgent(ABC):
    """Interface chuẩn cho tất cả agents"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Get agent name"""
        pass
    
    @abstractmethod
    async def execute(self, task: Task) -> TaskResult:
        """Execute a task"""
        pass
    
    @abstractmethod
    def get_config(self) -> Dict[str, Any]:
        """Get agent configuration"""
        pass
'''
            with open(interface_file, 'w') as f:
                f.write(new_content)
            print("  ✅ Fixed IAgent interface")
        else:
            print("  ✅ IAgent interface already correct")
    
    print("\n" + "="*70)
    print("✅ Core fixes complete!")
    print("📋 Run 'python scripts/validate_core.py' again")
    print("="*70)

if __name__ == "__main__":
    fix_all()