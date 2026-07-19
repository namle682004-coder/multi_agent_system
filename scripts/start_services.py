#!/usr/bin/env python3
"""Start AI OS services (Gateway + RAG + Research)"""

import subprocess
import time
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Màu sắc
GREEN = "\033[92m"
BLUE = "\033[94m"
YELLOW = "\033[93m"
RESET = "\033[0m"

SERVICES = [
    {
        "name": "Gateway",
        "module": "src.gateway.main:app",
        "port": 8080,
        "color": GREEN,
    },
    {
        "name": "RAG",
        "module": "src.agents.rag.main:app",
        "port": 8001,
        "color": BLUE,
    },
    {
        "name": "Research",
        "module": "src.agents.research.main:app",
        "port": 8002,
        "color": YELLOW,
    },
]


def run_service(service):
    """Run a single service"""
    name = service["name"]
    module = service["module"]
    color = service["color"]
    
    # Tách riêng để tránh lỗi f-string
    print(f"{color}▶ Starting {name} Service on port {service['port']}{RESET}")
    
    cmd = [
        "uvicorn",
        module,
        "--host", "0.0.0.0",
        "--port", str(service["port"]),
        "--reload",
    ]
    
    return subprocess.Popen(cmd)


def main():
    """Start all services"""
    print("\n" + "="*60)
    print("🚀 AI OS - Starting Gateway + RAG + Research")
    print("="*60 + "\n")
    
    processes = []
    
    for service in SERVICES:
        try:
            proc = run_service(service)
            processes.append(proc)
            print(f"✅ {service['name']} started (PID: {proc.pid})")
        except Exception as e:
            print(f"❌ Failed to start {service['name']}: {e}")
    
    print("\n" + "="*60)
    print("📡 Services Running:")
    print("="*60)
    
    for service in SERVICES:
        port = service["port"]
        name = service["name"]
        print(f"  - {name}: http://localhost:{port}")
        print(f"    Docs: http://localhost:{port}/docs")
        print(f"    Health: http://localhost:{port}/health")
    
    print("\n" + "="*60)
    print("🔗 Gateway Routes:")
    print("="*60)
    print("  - Gateway:  http://localhost:8080")
    print("  - RAG:      http://localhost:8080/api/v1/rag/...")
    print("  - Research: http://localhost:8080/api/v1/research/...")
    
    print("\n" + "="*60)
    print("🛑 Press Ctrl+C to stop all services")
    print("="*60 + "\n")
    
    try:
        # Wait for all processes
        for proc in processes:
            proc.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping all services...")
        for proc in processes:
            proc.terminate()
            proc.wait()
        print("✅ All services stopped")


if __name__ == "__main__":
    main()