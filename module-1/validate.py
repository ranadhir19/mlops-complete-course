#!/usr/bin/env python3
"""Module 1 top-level validation: runs every topic's validate.py.

Exit 0 only if all four topics (MLO 1.01-1.04) validate green.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPICS = ["mlo-1.01", "mlo-1.02", "mlo-1.03", "mlo-1.04"]


def main() -> int:
    failures = []
    for topic in TOPICS:
        validator = HERE / topic / "validate.py"
        print(f"=== {topic}: {validator} ===")
        result = subprocess.run(
            [sys.executable, str(validator)], cwd=str(validator.parent)
        )
        if result.returncode != 0:
            failures.append(topic)
    if failures:
        print(f"MODULE 1 VALIDATE: FAIL ({', '.join(failures)})")
        return 1
    print("MODULE 1 VALIDATE: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
