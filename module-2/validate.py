#!/usr/bin/env python3
"""Module 2 top-level validation: runs every topic's validate.py.

Exit 0 only if all four topics (MLO 2.01-2.04) validate green.
Working-directory independent.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPICS = ["mlo-2.01", "mlo-2.02", "mlo-2.03", "mlo-2.04"]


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
        print(f"MODULE 2 VALIDATE: FAIL ({', '.join(failures)})")
        return 1
    print("MODULE 2 VALIDATE: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
