"""Verify Skills loading and Connector authentication/health checks.

Run this locally (interactive OAuth flows may open a browser for Drive/Gmail).
"""

import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.skills.loader import SkillLoader
from src.skills.connectors.registry import get_connector


async def check_connector(name: str) -> dict:
    try:
        conn = get_connector(name)
        ok = await conn.authenticate()
        health = False
        try:
            health = await conn.health_check()
        except Exception:
            health = False
        return {"connector": name, "authenticated": bool(ok), "healthy": bool(health)}
    except Exception as e:
        return {"connector": name, "error": str(e)}


async def main():
    print("Loading skills from src/skills/definitions...")
    loader = SkillLoader()
    loaded = loader.load_all_skills()
    print(f"Loaded {loaded} skills.")

    connectors = ["gmail", "drive", "sheets", "browser"]
    results = []
    for c in connectors:
        print(f"Checking connector: {c}")
        res = await check_connector(c)
        print(res)
        results.append(res)

    print("Summary:")
    for r in results:
        print(r)


if __name__ == "__main__":
    asyncio.run(main())
