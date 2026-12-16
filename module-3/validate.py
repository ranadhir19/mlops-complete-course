#!/usr/bin/env python3
"""Module 3 top-level validation: runs every topic's validate.py.

Exit 0 only if all four topics (MLO 3.01-3.04) validate green.
Working-directory independent.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPICS = ["mlo-3.01", "mlo-3.02", "mlo-3.03", "mlo-3.04"]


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
        print(f"MODULE 3 VALIDATE: FAIL ({', '.join(failures)})")
        return 1
    print("MODULE 3 VALIDATE: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
