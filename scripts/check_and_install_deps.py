#!/usr/bin/env python3
"""
Kiểm tra và cài đặt các thư viện cần thiết
"""

import subprocess
import sys
import importlib
from typing import List, Tuple

# Danh sách thư viện cần thiết cho toàn bộ dự án
REQUIRED_PACKAGES = {
    # Core
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "pydantic": "pydantic",
    "pydantic_settings": "pydantic-settings",
    "python_dotenv": "python-dotenv",
    
    # Database
    "motor": "motor",
    "pymongo": "pymongo",
    "redis": "redis",
    "aio_pika": "aio-pika",
    
    # Vector DB
    "qdrant_client": "qdrant-client",
    
    # Storage
    "minio": "minio",
    "aiofiles": "aiofiles",
    
    # LLM
    "openai": "openai",
    "tiktoken": "tiktoken",
    
    # Web
    "httpx": "httpx",
    "websockets": "websockets",
    "sse_starlette": "sse-starlette",
    
    # Utils
    "numpy": "numpy",
    "pandas": "pandas",
    "loguru": "loguru",
    "python_json_logger": "python-json-logger",
}

# Thư viện không bắt buộc (chỉ cho dev)
OPTIONAL_PACKAGES = {
    "pytest": "pytest",
    "black": "black",
    "ruff": "ruff",
    "mypy": "mypy",
}


def check_package(import_name: str) -> bool:
    """Kiểm tra package có được import không"""
    try:
        importlib.import_module(import_name)
        return True
    except ImportError:
        return False


def install_package(package_name: str) -> bool:
    """Cài đặt package"""
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package_name
        ])
        return True
    except subprocess.CalledProcessError:
        return False


def main():
    print("=" * 60)
    print("📦 KIỂM TRA THƯ VIỆN")
    print("=" * 60)
    
    missing = []
    installed = []
    
    # Kiểm tra packages bắt buộc
    print("\n🔍 Kiểm tra packages bắt buộc:")
    for import_name, package_name in REQUIRED_PACKAGES.items():
        if check_package(import_name):
            print(f"  ✅ {package_name}")
            installed.append(package_name)
        else:
            print(f"  ❌ {package_name} (MISSING)")
            missing.append(package_name)
    
    # Kiểm tra packages optional
    print("\n📦 Kiểm tra packages optional:")
    for import_name, package_name in OPTIONAL_PACKAGES.items():
        if check_package(import_name):
            print(f"  ✅ {package_name} (optional)")
        else:
            print(f"  ⚠️ {package_name} (optional - not installed)")
    
    # Cài đặt packages thiếu
    if missing:
        print("\n" + "=" * 60)
        print(f"⚠️ Còn {len(missing)} packages thiếu. Tiến hành cài đặt...")
        print("=" * 60)
        
        for package in missing:
            print(f"📦 Cài đặt: {package}...")
            if install_package(package):
                print(f"  ✅ {package} installed")
            else:
                print(f"  ❌ {package} failed to install")
        
        # Kiểm tra lại
        print("\n" + "=" * 60)
        print("🔍 KIỂM TRA LẠI")
        print("=" * 60)
        
        still_missing = []
        for import_name, package_name in REQUIRED_PACKAGES.items():
            if check_package(import_name):
                print(f"  ✅ {package_name}")
            else:
                print(f"  ❌ {package_name} (STILL MISSING)")
                still_missing.append(package_name)
        
        if still_missing:
            print("\n⚠️ Vẫn còn thiếu, thử cài thủ công:")
            for pkg in still_missing:
                print(f"  pip install {pkg}")
    else:
        print("\n" + "=" * 60)
        print("✅ TẤT CẢ PACKAGES ĐÃ SẴN SÀNG!")
        print("=" * 60)
    
    # In ra lệnh chạy
    print("\n🚀 Chạy gateway:")
    print("  python -m uvicorn src.gateway.app:app --host 0.0.0.0 --port 8000 --reload")


if __name__ == "__main__":
    main()