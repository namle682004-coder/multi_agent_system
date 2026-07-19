# scripts/move_legacy_folders.py
#!/usr/bin/env python3
"""Tự động move các legacy folder vào đúng chỗ"""

import os
import shutil
from pathlib import Path

def move_legacy_folders():
    """Move all legacy folders"""
    
    root = Path(".")
    
    # Mapping: source → target
    moves = {
        "src/orchestrator/protocols": "src/core/protocols",
        "src/orchestrator/shared": "src/core/shared",
        "src/orchestrator/cost_control": "src/services/cost_control",
        "src/planning": "src/core",
        "src/parallel": "src/core",
        "src/message_bus": "src/core",
        "src/clients": "src/infrastructure/clients",
        "src/human_loop": "src/services",
        "src/streaming": "src/services",
    }
    
    for src, dst in moves.items():
        src_path = root / src
        dst_path = root / dst
        
        if not src_path.exists():
            print(f"⏭️ Source not found: {src}")
            continue
        
        # Create destination
        dst_path.mkdir(parents=True, exist_ok=True)
        
        # Move all files
        for item in src_path.iterdir():
            target = dst_path / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
                shutil.rmtree(item)
            else:
                shutil.move(str(item), str(target))
            print(f"✅ Moved: {item} → {target}")
        
        # Remove empty source
        if src_path.exists() and not any(src_path.iterdir()):
            src_path.rmdir()
            print(f"✅ Removed empty: {src}/")
        else:
            print(f"⚠️ Not empty: {src}/ (check manually)")

def main():
    print("🔧 Moving legacy folders...")
    print("="*60)
    move_legacy_folders()
    print("="*60)
    print("✅ Done!")

if __name__ == "__main__":
    main()