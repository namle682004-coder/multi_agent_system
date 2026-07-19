#!/usr/bin/env python3
from __future__ import annotations
"""Development setup script. Creates necessary directories and files."""

import os
from pathlib import Path


def main() -> None:
    print("Setting up development environment...")
    
    root_dir = Path(__file__).parent.parent.parent
    data_dir = root_dir / "data"
    logs_dir = root_dir / "logs"
    
    # Create required directories
    for d in [data_dir, logs_dir]:
        d.mkdir(parents=True, exist_ok=True)
        print(f"Ensured directory exists: {d}")
        
    # Create empty .env if it doesn't exist
    env_file = root_dir / ".env"
    if not env_file.exists():
        env_file.write_text("# Development Environment Variables\n")
        print("Created .env file")
        
    print("Development setup complete.")


if __name__ == "__main__":
    main()
