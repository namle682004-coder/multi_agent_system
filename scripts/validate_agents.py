# scripts/validate_agents.py
#!/usr/bin/env python3
"""Validate Agents Structure"""

import os
from pathlib import Path

def validate_agents():
    root = Path(".")
    agents_dir = root / "src" / "agents"
    
    print("="*70)
    print("🔍 VALIDATING AGENTS STRUCTURE")
    print("="*70)
    print(f"📂 Agents path: {agents_dir}\n")
    
    errors = []
    warnings = []
    
    # 1. Check required files
    required_files = [
        "__init__.py",
        "base.py",
        "registry.py",
        "factory.py",
    ]
    
    print("📄 Checking required files...")
    for f in required_files:
        path = agents_dir / f
        if path.exists():
            print(f"  ✅ {f}")
        else:
            errors.append(f"Missing: {f}")
            print(f"  ❌ {f} (MISSING)")
    
    # 2. Check agent directories
    agent_dirs = ["rag", "research", "writer", "editor", "evaluator", "critic", "guardrail"]
    
    print("\n📁 Checking agent directories...")
    for d in agent_dirs:
        path = agents_dir / d
        if path.exists() and path.is_dir():
            print(f"  ✅ {d}/")
            # Check each agent has required files
            agent_files = ["__init__.py", "agent.py", "config.py"]
            for f in agent_files:
                fpath = path / f
                if not fpath.exists():
                    warnings.append(f"{d}/ missing {f}")
                    print(f"    ⚠️ {d}/{f} (MISSING)")
        else:
            warnings.append(f"Agent directory missing: {d}")
            print(f"  ⚠️ {d}/ (MISSING)")
    
    # 3. Check additional files
    extra_files = ["base_memory.py", "base_tool.py", "base_worker.py", "react_loop.py"]
    print("\n📄 Checking utility files...")
    for f in extra_files:
        path = agents_dir / f
        if path.exists():
            print(f"  ✅ {f}")
        else:
            warnings.append(f"Utility file missing: {f}")
            print(f"  ⚠️ {f} (MISSING - optional)")
    
    # 4. Check data/ eval/ ingest/ guardrail/ (if they are agents or services)
    legacy_dirs = ["data", "eval", "ingest", "guardrail"]
    print("\n📁 Checking legacy directories...")
    for d in legacy_dirs:
        path = agents_dir / d
        if path.exists():
            # Check if it's a proper agent
            has_agent = (path / "agent.py").exists()
            has_init = (path / "__init__.py").exists()
            if has_agent and has_init:
                print(f"  ✅ {d}/ (valid agent)")
            else:
                warnings.append(f"{d}/ exists but missing agent.py or __init__.py")
                print(f"  ⚠️ {d}/ (incomplete agent)")
    
    print("\n" + "="*70)
    print("📊 AGENTS VALIDATION REPORT")
    print("="*70)
    
    if errors:
        print(f"❌ ERRORS: {len(errors)}")
        for e in errors:
            print(f"  ❌ {e}")
    else:
        print("✅ No errors found")
    
    if warnings:
        print(f"⚠️ WARNINGS: {len(warnings)}")
        for w in warnings:
            print(f"  ⚠️ {w}")
    else:
        print("✅ No warnings found")
    
    if not errors:
        print("\n✅ AGENTS STRUCTURE VALID!")
    else:
        print("\n❌ AGENTS STRUCTURE NEEDS FIX")
    
    print("="*70)

if __name__ == "__main__":
    validate_agents()