from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR_DIR = ROOT / "vendor"
SOURCE_DIR = VENDOR_DIR / "Hands-On-AI-Engineering"
SOURCE_URL = "https://github.com/Sumanth077/Hands-On-AI-Engineering.git"


def main() -> None:
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)
    if SOURCE_DIR.exists():
        print(f"Source repo already exists: {SOURCE_DIR}")
        return
    subprocess.run(
        ["git", "clone", "--depth", "1", SOURCE_URL, str(SOURCE_DIR)],
        cwd=str(ROOT),
        check=True,
    )
    print(f"Cloned {SOURCE_URL} -> {SOURCE_DIR}")


if __name__ == "__main__":
    main()
