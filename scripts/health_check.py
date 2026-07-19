#!/usr/bin/env python3
"""Health check script for AI OS services"""

import asyncio
import aiohttp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.services.core.config import settings


async def check_service(url: str, name: str) -> bool:
    """Check if a service is healthy"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=5) as response:
                if response.status == 200:
                    print(f"✅ {name}: OK")
                    return True
                else:
                    print(f"❌ {name}: Status {response.status}")
                    return False
    except Exception as e:
        print(f"❌ {name}: {str(e)}")
        return False


async def main():
    """Run health checks"""
    print("\n🔍 AI OS Health Check\n" + "=" * 40)
    
    checks = [
        (settings.api_health_url, "API Gateway"),
        (settings.qdrant_health_url, "Qdrant"),
        ("http://localhost:6379/ping", "Redis"),
    ]
    
    results = await asyncio.gather(*[check_service(url, name) for url, name in checks])
    
    print("=" * 40)
    if all(results):
        print("✅ All services are healthy!")
        return 0
    else:
        print("❌ Some services are unhealthy")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))









#     # 1. Start services
# ./scripts/start.sh

# # 2. Check health
# python scripts/health_check.py

# # 3. Test file service
# python -m src.file_service.main test_files/sample.pdf

# # 4. Stop services
# ./scripts/stop.sh

# # 5. View logs
# docker-compose logs -f qdrant
# docker-compose logs -f api-gateway